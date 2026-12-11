package com.indominusrex.mod;

import com.indominusrex.mod.registry.ModEntities;
import com.indominusrex.mod.registry.ModItems;
import com.indominusrex.mod.registry.ModSounds;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

/** Indominus Rex - tek mob (Indominus Rex) ve tek spawn egg ekleyen mod. */
@Mod(IndominusRexMod.MODID)
public class IndominusRexMod {
    public static final String MODID = "indominusrex";

    public IndominusRexMod() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();
        ModSounds.SOUND_EVENTS.register(modBus);
        ModEntities.ENTITY_TYPES.register(modBus);
        ModItems.ITEMS.register(modBus);
        modBus.addListener(this::addCreative);
    }

    /** Spawn egg'i yaratici moddaki "Spawn Eggs" sekmesine koyar. */
    private void addCreative(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(ModItems.INDOMINUS_REX_SPAWN_EGG);
        }
    }
}
