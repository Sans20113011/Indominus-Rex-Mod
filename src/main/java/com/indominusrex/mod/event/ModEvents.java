package com.indominusrex.mod.event;

import com.indominusrex.mod.IndominusRexMod;
import com.indominusrex.mod.entity.IndominusRexEntity;
import com.indominusrex.mod.registry.ModEntities;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = IndominusRexMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class ModEvents {
    private ModEvents() {}

    @SubscribeEvent
    public static void onEntityAttributes(EntityAttributeCreationEvent event) {
        event.put(ModEntities.INDOMINUS_REX.get(), IndominusRexEntity.createAttributes().build());
    }
}
