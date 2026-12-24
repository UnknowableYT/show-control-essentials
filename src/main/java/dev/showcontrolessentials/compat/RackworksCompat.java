package dev.showcontrolessentials.compat;

import dev.showcontrolessentials.MidiInterfaceMod;
import dev.showcontrolessentials.block.ConsoleModel;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;
import org.jetbrains.annotations.Nullable;

/**
 * The optional link to RackWorks. Its classes are named only in {@link RackworksGear}, which is not
 * touched unless RackWorks is installed.
 */
public final class RackworksCompat {
    private static boolean on = ModList.get() != null && ModList.get().isLoaded("rackworks");

    private RackworksCompat() {
    }

    /**
     * Registers a rack unit, block and item, as RackWorks gear, so that its racks take it.
     *
     * @return null when RackWorks is not there or does not fit; nothing has been registered then
     */
    @Nullable
    public static RegistryObject<Block> register(DeferredRegister<Block> blocks, DeferredRegister<Item> items,
                                                 ConsoleModel model) {
        if (!on || model.rack() == null) {
            return null;
        }
        try {
            return RackworksGear.register(blocks, items, model);
        } catch (LinkageError e) {
            on = false;
            MidiInterfaceMod.LOGGER.warn("This RackWorks does not take rack units from other mods; they stay plain blocks: {}",
                    e.toString());
            return null;
        }
    }
}
