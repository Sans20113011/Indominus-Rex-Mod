package com.indominusrex.mod.entity;

import com.indominusrex.mod.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.AnimationState;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.EnumSet;

/**
 * Indominus Rex: devasa, beyaz-gri, hizli ve olumcul bir avci.
 * Animasyonlar GeckoLib 4 ile (idle / walk / run, tetiklenen bite ve roar).
 */
public class IndominusRexEntity extends Monster implements GeoEntity {
    // ------------------------------------------------------------------ ayarlar (istedigin gibi degistir)
    private static final double MAX_HEALTH = 300.0D;
    private static final double MOVE_SPEED = 0.28D;       // temel hiz (zombi 0.23)
    private static final double ATTACK_DAMAGE = 20.0D;    // 10 kalp
    private static final double CHASE_SPEED_MULT = 1.2D;  // kovalarken hiz carpani
    private static final double WANDER_SPEED_MULT = 0.55D;
    private static final int ROAR_FREEZE_TICKS = 30;      // kukrerken durma suresi
    private static final int ROAR_COOLDOWN_TICKS = 240;
    private static final int BITE_WINDUP_TICKS = 8;       // isirma animasyonu -> hasar gecikmesi
    private static final int BITE_COOLDOWN_TICKS = 32;

    // ------------------------------------------------------------------ animasyonlar
    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.indominus_rex.idle");
    private static final RawAnimation WALK = RawAnimation.begin().thenLoop("animation.indominus_rex.walk");
    private static final RawAnimation RUN = RawAnimation.begin().thenLoop("animation.indominus_rex.run");
    private static final RawAnimation BITE = RawAnimation.begin().thenPlay("animation.indominus_rex.bite");
    private static final RawAnimation ROAR = RawAnimation.begin().thenPlay("animation.indominus_rex.roar");

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    private int roarTicks;
    private int lastRoarTick = -ROAR_COOLDOWN_TICKS;
    private int lastStepTick;

    public IndominusRexEntity(EntityType<? extends IndominusRexEntity> type, Level level) {
        super(type, level);
        this.xpReward = 200;
        this.setMaxUpStep(1.5F);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, MAX_HEALTH)
                .add(Attributes.MOVEMENT_SPEED, MOVE_SPEED)
                .add(Attributes.ATTACK_DAMAGE, ATTACK_DAMAGE)
                .add(Attributes.ATTACK_KNOCKBACK, 1.5D)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.8D)
                .add(Attributes.ARMOR, 8.0D)
                .add(Attributes.FOLLOW_RANGE, 48.0D);
    }

    // ------------------------------------------------------------------ yapay zeka
    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(1, new RexAttackGoal(this));
        this.goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, WANDER_SPEED_MULT));
        this.goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 32.0F));
        this.goalSelector.addGoal(7, new RandomLookAroundGoal(this));

        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
        this.targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, AbstractVillager.class, false));
        this.targetSelector.addGoal(4, new NearestAttackableTargetGoal<>(this, Animal.class, false));
    }

    @Override
    public void tick() {
        super.tick();
        if (this.roarTicks > 0) {
            this.roarTicks--;
        }
    }

    @Override
    public void setTarget(LivingEntity target) {
        boolean hadTarget = this.getTarget() != null;
        super.setTarget(target);
        // hedef ilk kez bulundugunda kukre
        if (target != null && !hadTarget && !this.level().isClientSide
                && this.tickCount - this.lastRoarTick > ROAR_COOLDOWN_TICKS) {
            this.roar();
        }
    }

    public void roar() {
        if (this.level().isClientSide) {
            return;
        }
        this.lastRoarTick = this.tickCount;
        this.roarTicks = ROAR_FREEZE_TICKS;
        this.getNavigation().stop();
        this.triggerAnim("action", "roar");
        this.playSound(ModSounds.ROAR.get(), 1.6F, 0.95F + this.getRandom().nextFloat() * 0.1F);
    }

    public boolean isRoaring() {
        return this.roarTicks > 0;
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean hit = super.doHurtTarget(target);
        if (hit) {
            this.playSound(ModSounds.BITE.get(), 1.0F, 0.95F + this.getRandom().nextFloat() * 0.1F);
        }
        return hit;
    }

    @Override
    public boolean removeWhenFarAway(double distanceToClosestPlayer) {
        return false;
    }

    @Override
    public int getMaxHeadYRot() {
        return 40;
    }

    /** Kuyruk ve boyun hitbox'in disina tastigi icin kamera culling kutusunu buyutur. */
    @Override
    public AABB getBoundingBoxForCulling() {
        return this.getBoundingBox().inflate(9.0D, 1.5D, 9.0D);
    }

    // ------------------------------------------------------------------ sesler
    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 400;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        int gap = this.isAggressive() ? 8 : 14;
        if (this.tickCount - this.lastStepTick < gap) {
            return;
        }
        this.lastStepTick = this.tickCount;
        SoundEvent step = this.isAggressive() ? ModSounds.RUN_STEP.get() : ModSounds.STEP.get();
        this.playSound(step, 1.0F, 0.95F + this.getRandom().nextFloat() * 0.1F);
    }

    // ------------------------------------------------------------------ GeckoLib
    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        // "movement": bacak/govde/kuyruk/kol   |   "action": boyun/kafa/cene (isirma, kukreme)
        controllers.add(new AnimationController<>(this, "movement", 6, this::movementPredicate));
        controllers.add(new AnimationController<>(this, "action", 2, state -> PlayState.STOP)
                .triggerableAnim("bite", BITE)
                .triggerableAnim("roar", ROAR));
    }

    private PlayState movementPredicate(AnimationState<IndominusRexEntity> state) {
        if (state.isMoving()) {
            return state.setAndContinue(this.isAggressive() ? RUN : WALK);
        }
        return state.setAndContinue(IDLE);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }

    // ------------------------------------------------------------------ saldiri hedefi
    /** Hedefe kosar, menzile girince isirma animasyonunu baslatir ve hasari isirma aninda verir. */
    private static class RexAttackGoal extends Goal {
        private final IndominusRexEntity rex;
        private int repathDelay;
        private int attackCooldown;
        private int biteTimer = -1;

        RexAttackGoal(IndominusRexEntity rex) {
            this.rex = rex;
            this.setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            LivingEntity target = this.rex.getTarget();
            return target != null && target.isAlive();
        }

        @Override
        public boolean canContinueToUse() {
            LivingEntity target = this.rex.getTarget();
            if (target == null || !target.isAlive()) {
                return false;
            }
            if (target instanceof Player player) {
                return !player.isSpectator() && !player.isCreative();
            }
            return true;
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void start() {
            this.rex.setAggressive(true);
            this.repathDelay = 0;
            this.biteTimer = -1;
        }

        @Override
        public void stop() {
            this.rex.setAggressive(false);
            this.rex.getNavigation().stop();
            this.biteTimer = -1;
        }

        @Override
        public void tick() {
            LivingEntity target = this.rex.getTarget();
            if (target == null) {
                return;
            }
            this.rex.getLookControl().setLookAt(target, 30.0F, 30.0F);
            if (this.attackCooldown > 0) {
                this.attackCooldown--;
            }

            if (this.rex.isRoaring()) {
                this.rex.getNavigation().stop();
                return;
            }

            double reach = this.rex.getBbWidth() * 1.7D + target.getBbWidth();
            double reachSqr = reach * reach;
            double distSqr = this.rex.distanceToSqr(target);

            if (this.biteTimer >= 0) {
                this.rex.getNavigation().stop();
                if (--this.biteTimer == 0) {
                    if (distSqr <= reachSqr * 1.4D) {
                        this.rex.doHurtTarget(target);
                    }
                    this.biteTimer = -1;
                }
                return;
            }

            if (--this.repathDelay <= 0) {
                this.repathDelay = 4 + this.rex.getRandom().nextInt(7);
                if (distSqr > reachSqr * 0.5D) {
                    this.rex.getNavigation().moveTo(target, CHASE_SPEED_MULT);
                } else {
                    this.rex.getNavigation().stop();
                }
            }

            if (this.attackCooldown <= 0 && distSqr <= reachSqr) {
                this.attackCooldown = BITE_COOLDOWN_TICKS;
                this.biteTimer = BITE_WINDUP_TICKS;
                this.rex.triggerAnim("action", "bite");
            }
        }
    }
}
