package dev.showcontrolessentials.registry;

import dev.showcontrolessentials.MidiInterfaceMod;
import dev.showcontrolessentials.block.ConsoleBlock;
import dev.showcontrolessentials.block.ConsoleModel;
import dev.showcontrolessentials.block.MidiInterfaceBlock;
import dev.showcontrolessentials.block.QuadConsoleBlock;
import dev.showcontrolessentials.block.TripleConsoleBlock;
import dev.showcontrolessentials.block.WideConsoleBlock;
import dev.showcontrolessentials.compat.RackworksCompat;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.function.Supplier;

public final class ModBlocks {
    public static final DeferredRegister<Block> BLOCKS =
            DeferredRegister.create(ForgeRegistries.BLOCKS, MidiInterfaceMod.MOD_ID);
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, MidiInterfaceMod.MOD_ID);

    public static final RegistryObject<Block> MIDI_INTERFACE =
            BLOCKS.register("midi_interface", MidiInterfaceBlock::new);
    public static final RegistryObject<Block> MIDI_BUTTON =
            BLOCKS.register("midi_button", dev.showcontrolessentials.block.MidiButtonBlock::new);

    public static final RegistryObject<Item> MIDI_INTERFACE_ITEM =
            ITEMS.register("midi_interface", () -> new BlockItem(MIDI_INTERFACE.get(), new Item.Properties()));
    public static final RegistryObject<Item> MIDI_BUTTON_ITEM =
            ITEMS.register("midi_button", () -> new BlockItem(MIDI_BUTTON.get(), new Item.Properties()));

    /** Decorative consoles, in creative tab order. */
    public static final Map<ConsoleModel, Supplier<Item>> CONSOLE_ITEMS = registerConsoles();

    private ModBlocks() {
    }

    private static Map<ConsoleModel, Supplier<Item>> registerConsoles() {
        Map<ConsoleModel, Supplier<Item>> items = new EnumMap<>(ConsoleModel.class);
        for (ConsoleModel model : ConsoleModel.values()) {
            RegistryObject<Block> gear = RackworksCompat.register(BLOCKS, ITEMS, model);
            if (gear != null) {
                items.put(model, () -> gear.get().asItem());
                continue;
            }
            RegistryObject<Block> block = BLOCKS.register(model.id(),
                    () -> switch (model.parts()) {
                        case 1 -> new ConsoleBlock(model);
                        case 2 -> new WideConsoleBlock(model);
                        case 3 -> new TripleConsoleBlock(model);
                        default -> new QuadConsoleBlock(model);
                    });
            items.put(model, ITEMS.register(model.id(), () -> new BlockItem(block.get(), new Item.Properties())));
        }
        return Collections.unmodifiableMap(items);
    }

    public static void register(IEventBus bus) {
        BLOCKS.register(bus);
        ITEMS.register(bus);
    }
}
