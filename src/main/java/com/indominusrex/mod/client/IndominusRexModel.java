package com.indominusrex.mod.client;

import com.indominusrex.mod.IndominusRexMod;
import com.indominusrex.mod.entity.IndominusRexEntity;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import software.bernie.geckolib.constant.DataTickets;
import software.bernie.geckolib.core.animatable.model.CoreGeoBone;
import software.bernie.geckolib.core.animation.AnimationState;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.model.data.EntityModelData;

public class IndominusRexModel extends GeoModel<IndominusRexEntity> {
    private static final ResourceLocation MODEL =
            new ResourceLocation(IndominusRexMod.MODID, "geo/indominus_rex.geo.json");
    private static final ResourceLocation TEXTURE =
            new ResourceLocation(IndominusRexMod.MODID, "textures/entity/indominus_rex.png");
    private static final ResourceLocation ANIMATION =
            new ResourceLocation(IndominusRexMod.MODID, "animations/indominus_rex.animation.json");

    @Override
    public ResourceLocation getModelResource(IndominusRexEntity animatable) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(IndominusRexEntity animatable) {
        return TEXTURE;
    }

    @Override
    public ResourceLocation getAnimationResource(IndominusRexEntity animatable) {
        return ANIMATION;
    }

    /**
     * Kafa, bakilan yone doner. "head_look" kemigi hicbir animasyonda kullanilmaz, bu yuzden
     * isirma/kukreme animasyonlari (head, jaw, neck) ile cakismaz.
     */
    @Override
    public void setCustomAnimations(IndominusRexEntity animatable, long instanceId, AnimationState<IndominusRexEntity> animationState) {
        super.setCustomAnimations(animatable, instanceId, animationState);

        CoreGeoBone headLook = this.getAnimationProcessor().getBone("head_look");
        if (headLook != null) {
            EntityModelData data = animationState.getData(DataTickets.ENTITY_MODEL_DATA);
            headLook.setRotX(Mth.clamp(data.headPitch(), -35.0F, 35.0F) * Mth.DEG_TO_RAD * 0.8F);
            headLook.setRotY(Mth.clamp(data.netHeadYaw(), -45.0F, 45.0F) * Mth.DEG_TO_RAD * 0.8F);
        }
    }
}
