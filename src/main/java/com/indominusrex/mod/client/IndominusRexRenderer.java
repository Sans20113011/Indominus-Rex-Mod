package com.indominusrex.mod.client;

import com.indominusrex.mod.entity.IndominusRexEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class IndominusRexRenderer extends GeoEntityRenderer<IndominusRexEntity> {
    public IndominusRexRenderer(EntityRendererProvider.Context context) {
        super(context, new IndominusRexModel());
        this.shadowRadius = 2.2F;
    }
}
