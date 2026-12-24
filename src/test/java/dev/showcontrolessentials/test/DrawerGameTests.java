package dev.showcontrolessentials.test;

import dev.showcontrolessentials.MidiInterfaceMod;
import dev.showcontrolessentials.block.ConsoleModel;
import dev.showcontrolessentials.block.WideConsoleBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.registries.ForgeRegistries;

@GameTestHolder(MidiInterfaceMod.MOD_ID)
@PrefixGameTestTemplate(false)
public final class DrawerGameTests {
    private static Block block(ConsoleModel model) {
        return ForgeRegistries.BLOCKS.getValue(new ResourceLocation(MidiInterfaceMod.MOD_ID, model.id()));
    }

    /** Which consoles have drawers, and how many. */
    @GameTest(template = "empty")
    public static void drawerCounts(GameTestHelper helper) {
        for (ConsoleModel model : ConsoleModel.values()) {
            int expected = switch (model) {
                case GRANDMA2_FULL_SIZE -> 3;
                case GRANDMA2_LIGHT, ETC_EOS_APEX_10, ETC_EOS_APEX_20 -> 2;
                case GRANDMA3_FULL_SIZE, GRANDMA3_FULL_SIZE_CRV, GRANDMA3_LIGHT, GRANDMA3_LIGHT_CRV, ETC_EOS_APEX_5,
                        ETC_EOS_APEX_FP, ETC_GIO_AT_5, ETC_COBALT_10, ETC_COBALT_20, ETC_TOUR_HOG, ETC_STAGE_HOG,
                        ETC_HOG_4, ETC_HOG_4_18 -> 1;
                default -> 0;
            };
            helper.assertTrue(model.drawers().size() == expected, model.id() + " has " + model.drawers().size() + " drawers");
        }
        helper.succeed();
    }

    /** Clicks every drawer of every console in all four directions: only it moves, on all parts, and its hitbox follows. */
    @GameTest(template = "empty")
    public static void clickingTogglesOneDrawerOnEveryPart(GameTestHelper helper) {
        for (ConsoleModel model : ConsoleModel.values()) {
            for (Direction facing : Direction.Plane.HORIZONTAL) {
                if (!model.drawers().isEmpty()) {
                    check(helper, model, facing);
                }
            }
        }
        helper.succeed();
    }

    private static void check(GameTestHelper helper, ConsoleModel model, Direction facing) {
        String name = model.id() + " facing " + facing;
        Block block = block(model);
        BlockPos left = helper.absolutePos(new BlockPos(4, 2, 4));
        var level = helper.getLevel();
        BlockState state = block.defaultBlockState().setValue(WideConsoleBlock.FACING, facing);
        level.setBlock(left, state, Block.UPDATE_ALL);
        block.setPlacedBy(level, left, state, null, ItemStack.EMPTY);
        Direction right = facing.getCounterClockWise();
        Player player = helper.makeMockPlayer();
        for (int d = 0; d < model.drawers().size(); d++) {
            ConsoleModel.Drawer drawer = model.drawers().get(d);
            // Distance from the left end of the first block to the middle of the drawer, to the operator's right.
            double along = model.parts() / 2.0 - (drawer.x0() + drawer.x1()) / 2;
            int part = (int) along;
            BlockPos pos = left.relative(right, part);
            Vec3 hit = Vec3.atCenterOf(pos).add(Vec3.atLowerCornerOf(right.getNormal()).scale(along - part - 0.5));
            for (boolean open : new boolean[] {true, false}) {
                level.getBlockState(pos).use(level, player, InteractionHand.MAIN_HAND, new BlockHitResult(hit, Direction.UP, pos, false));
                for (int i = 0; i < model.parts(); i++) {
                    BlockState s = level.getBlockState(left.relative(right, i));
                    helper.assertTrue(s.is(block), name + " lost part " + i);
                    for (int o = 0; o < model.drawers().size(); o++) {
                        helper.assertTrue(s.getValue(WideConsoleBlock.DRAWERS.get(o)) == (open && o == d),
                                name + ": drawer " + (o + 1) + " wrong on part " + i + " after clicking drawer " + (d + 1));
                    }
                }
                AABB box = level.getBlockState(pos).getShape(level, pos).bounds();
                double reach = switch (facing) {
                    case NORTH -> -box.minZ;
                    case SOUTH -> box.maxZ - 1;
                    case WEST -> -box.minX;
                    default -> box.maxX - 1;
                };
                helper.assertTrue(open ? reach > 0.2 && reach < 0.7 : reach < 1.0E-3, name + ": hitbox reaches " + reach + " when open=" + open);
            }
        }
        for (int i = 0; i < model.parts(); i++) {
            level.setBlock(left.relative(right, i), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2 | 16);
        }
    }
}
