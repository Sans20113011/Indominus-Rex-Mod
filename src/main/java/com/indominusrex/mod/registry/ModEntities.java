package com.indominusrex.mod.registry;

import com.indominusrex.mod.IndominusRexMod;
import com.indominusrex.mod.entity.IndominusRexEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModEntities {
    public static final DeferredRegister<EntityType<?>> ENTITY_TYPES =
            DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, IndominusRexMod.MODID);

    public static final RegistryObject<EntityType<IndominusRexEntity>> INDOMINUS_REX = ENTITY_TYPES.register(
            "indominus_rex",
            () -> EntityType.Builder.of(IndominusRexEntity::new, MobCategory.MONSTER)
                    .sized(3.0F, 4.8F)
                    .clientTrackingRange(10)
                    .build("indominus_rex"));

    private ModEntities() {}
}
