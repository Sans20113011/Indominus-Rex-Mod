package com.indominusrex.mod.registry;

import com.indominusrex.mod.IndominusRexMod;
import net.minecraft.world.item.Item;
import net.minecraftforge.common.ForgeSpawnEggItem;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModItems {
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, IndominusRexMod.MODID);

    /** Modun tek spawn egg'i. Renkler: kirik beyaz govde / koyu gri benekler. */
    public static final RegistryObject<Item> INDOMINUS_REX_SPAWN_EGG = ITEMS.register("indominus_rex_spawn_egg",
            () -> new ForgeSpawnEggItem(ModEntities.INDOMINUS_REX, 0xD9D5CB, 0x4A4642, new Item.Properties()));

    private ModItems() {}
}
