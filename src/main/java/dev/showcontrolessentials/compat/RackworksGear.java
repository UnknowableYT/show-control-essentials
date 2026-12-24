package dev.showcontrolessentials.compat;

import com.rackworks.api.AddonGear;
import com.rackworks.gear.Footprint;
import com.rackworks.gear.GearSpec;
import dev.showcontrolessentials.block.ConsoleModel;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

/** Only loaded with RackWorks installed. */
final class RackworksGear {
    /** Half of a 482 mm front at two blocks to the metre. */
    private static final double HALF_WIDTH = 0.4826;
    /** Thickness of the ears in front of the rails. */
    private static final double EAR = 0.008;
    private static final int TOOLTIP_LINES = 2;

    private RackworksGear() {
    }

    static RegistryObject<Block> register(DeferredRegister<Block> blocks, DeferredRegister<Item> items, ConsoleModel model) {
        ConsoleModel.Rack rack = model.rack();
        AABB body = new AABB(0.5 - HALF_WIDTH, 0, rack.mountZ() - EAR, 0.5 + HALF_WIDTH, rack.height(), rack.rearZ());
        return AddonGear.register(blocks, items, new GearSpec(model.id(), GearSpec.Kind.RACK_UNIT, GearSpec.Material.METAL,
                new Footprint(0, 0, 0, 0, 0), body, rack.units(), rack.mountZ(), TOOLTIP_LINES, 0, null, null, null));
    }
}
