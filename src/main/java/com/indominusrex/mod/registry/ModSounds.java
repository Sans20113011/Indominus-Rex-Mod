package com.indominusrex.mod.registry;

import com.indominusrex.mod.IndominusRexMod;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModSounds {
    public static final DeferredRegister<SoundEvent> SOUND_EVENTS =
            DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, IndominusRexMod.MODID);

    // ikinci parametre: sesin sunucudan gonderildigi menzil (blok)
    public static final RegistryObject<SoundEvent> ROAR = register("entity.indominus_rex.roar", 64.0F);
    public static final RegistryObject<SoundEvent> AMBIENT = register("entity.indominus_rex.ambient", 48.0F);
    public static final RegistryObject<SoundEvent> HURT = register("entity.indominus_rex.hurt", 40.0F);
    public static final RegistryObject<SoundEvent> DEATH = register("entity.indominus_rex.death", 64.0F);
    public static final RegistryObject<SoundEvent> BITE = register("entity.indominus_rex.bite", 40.0F);
    public static final RegistryObject<SoundEvent> STEP = register("entity.indominus_rex.step", 36.0F);
    public static final RegistryObject<SoundEvent> RUN_STEP = register("entity.indominus_rex.run_step", 36.0F);

    private ModSounds() {}

    private static RegistryObject<SoundEvent> register(String name, float range) {
        return SOUND_EVENTS.register(name,
                () -> SoundEvent.createFixedRangeEvent(new ResourceLocation(IndominusRexMod.MODID, name), range));
    }
}
