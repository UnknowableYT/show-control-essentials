package dev.showcontrolessentials.test;

import dev.showcontrolessentials.MidiInterfaceMod;
import dev.showcontrolessentials.block.ConsoleModel;
import dev.showcontrolessentials.registry.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.Arrays;
import java.util.List;

/** Runs with and without RackWorks (gradlew runGameTestServer, with -Prackworks for the first). */
@GameTestHolder(MidiInterfaceMod.MOD_ID)
@PrefixGameTestTemplate(false)
public final class RackUnitGameTests {
    static final boolean RACKWORKS = ModList.get().isLoaded("rackworks");

    static List<ConsoleModel> units() {
        return Arrays.stream(ConsoleModel.values()).filter(m -> m.rack() != null).toList();
    }

    static ItemStack stack(ConsoleModel model) {
        return new ItemStack(ModBlocks.CONSOLE_ITEMS.get(model).get());
    }

    /** Every open rack case of RackWorks, by registry name. */
    static List<Block> racks() {
        return ForgeRegistries.BLOCKS.getEntries().stream()
                .filter(e -> e.getKey().location().getNamespace().equals("rackworks"))
                .filter(e -> e.getKey().location().getPath().matches("(roadcase|rack)_.*_open"))
                .map(java.util.Map.Entry::getValue).filter(b -> b.getClass().getSimpleName().contains("RackCase")).toList();
    }

    static Object call(Object target, String name, Class<?>[] types, Object... args) {
        try {
            return target.getClass().getMethod(name, types).invoke(target, args);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(name, e);
        }
    }

    static ItemStack unitAt(BlockEntity rack, int slot) {
        return (ItemStack) call(rack, "unitAt", new Class<?>[] {int.class}, slot);
    }

    /** A 482 mm front at 2x is one block wide, and the unit keeps to its height in rack units. */
    @GameTest(template = "empty")
    public static void rackUnitsHaveRackSize(GameTestHelper helper) {
        helper.assertTrue(units().size() >= 9, "only " + units().size() + " rack units");
        for (ConsoleModel model : units()) {
            Block block = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(MidiInterfaceMod.MOD_ID, model.id()));
            helper.assertTrue(model.parts() == 1, model.id() + " is " + model.parts() + " blocks wide");
            helper.assertTrue(model.rack().height() <= model.rack().units() * 0.0889, model.id() + " is too high");
            BlockPos pos = helper.absolutePos(new BlockPos(4, 2, 4));
            helper.getLevel().setBlock(pos, block.defaultBlockState(), Block.UPDATE_ALL);
            AABB box = helper.getLevel().getBlockState(pos).getShape(helper.getLevel(), pos).bounds();
            helper.assertTrue(Math.abs(box.getXsize() - 0.965) < 0.01, model.id() + " is " + box.getXsize() + " wide");
            helper.assertTrue(Math.abs(box.maxY - model.rack().height()) < 0.01, model.id() + " is " + box.maxY + " high");
            helper.getLevel().setBlock(pos, Blocks.AIR.defaultBlockState(), 2 | 16);
        }
        helper.succeed();
    }

    /** Right-clicks every unit into every open rack case of RackWorks, and takes it out again. */
    @GameTest(template = "empty")
    public static void everyRackTakesEveryUnit(GameTestHelper helper) {
        if (!RACKWORKS) {
            helper.succeed();
            return;
        }
        ServerLevel level = helper.getLevel();
        BlockPos pos = helper.absolutePos(new BlockPos(4, 2, 4));
        Player player = helper.makeMockPlayer();
        List<Block> racks = racks();
        helper.assertTrue(racks.size() >= 8, "only found " + racks.size() + " rack cases");
        int installed = 0;
        for (Block rack : racks) {
            BlockState state = rack.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.NORTH);
            for (ConsoleModel model : units()) {
                level.setBlock(pos, state, 2 | 16);
                BlockEntity entity = level.getBlockEntity(pos);
                int slots = (int) call(entity, "slots", new Class<?>[0]);
                player.setItemInHand(InteractionHand.MAIN_HAND, stack(model));
                state.use(level, player, InteractionHand.MAIN_HAND,
                        new BlockHitResult(Vec3.atCenterOf(pos), Direction.NORTH, pos, false));
                int found = -1;
                for (int s = 0; s < slots; s++) {
                    if (unitAt(entity, s).is(stack(model).getItem())) {
                        found = s;
                    }
                }
                helper.assertTrue(found >= 0, rack + " does not take " + model.id());
                int[] cover = (int[]) call(entity, "coverage", new Class<?>[0]);
                int bottom = found;
                helper.assertTrue(Arrays.stream(cover).filter(c -> c == bottom).count() == model.rack().units(),
                        model.id() + " fills the wrong number of rack units");
                ItemStack out = (ItemStack) call(entity, "remove", new Class<?>[] {int.class}, found);
                helper.assertTrue(out.is(stack(model).getItem()) && unitAt(entity, found).isEmpty(), model.id() + " does not come out");
                level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2 | 16);
                installed++;
            }
        }
        MidiInterfaceMod.LOGGER.info("Rack test: {} rack units in {} rack cases, {} installs", units().size(), racks.size(), installed);
        helper.succeed();
    }
}
