package dev.showcontrolessentials.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

import java.util.Map;

/** A console wider than one block. Left and right are as seen by the operator. */
public class WideConsoleBlock extends ConsoleBlock {
    public static final EnumProperty<Part> PART = EnumProperty.create("part", Part.class);

    private final Map<Direction, VoxelShape> leftShapes;
    private final Map<Direction, VoxelShape> rightShapes;

    public WideConsoleBlock(ConsoleModel model) {
        super(model, properties().pushReaction(PushReaction.DESTROY));
        // The operator's right is -x for a north-facing console, so the seam is at x=0 of the left half.
        this.leftShapes = shapes(model, 0);
        this.rightShapes = shapes(model, 1);
        registerDefaultState(defaultBlockState().setValue(PART, Part.LEFT));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(PART);
    }

    /** Direction from this half to the other one. */
    private static Direction toOther(BlockState state) {
        Direction right = state.getValue(FACING).getCounterClockWise();
        return state.getValue(PART) == Part.LEFT ? right : right.getOpposite();
    }

    private boolean isOtherHalf(BlockState state, BlockState other) {
        return other.is(this)
                && other.getValue(FACING) == state.getValue(FACING)
                && other.getValue(PART) != state.getValue(PART);
    }

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = super.getStateForPlacement(context);
        for (Part part : Part.values()) {
            BlockState candidate = state.setValue(PART, part);
            BlockPos other = context.getClickedPos().relative(toOther(candidate));
            Level level = context.getLevel();
            if (level.getWorldBorder().isWithinBounds(other) && level.getBlockState(other).canBeReplaced(context)) {
                return candidate;
            }
        }
        return null;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        if (!level.isClientSide) {
            level.setBlock(pos.relative(toOther(state)), state.cycle(PART), Block.UPDATE_ALL);
        }
    }

    @Override
    public BlockState updateShape(BlockState state, Direction direction, BlockState neighbor, LevelAccessor level,
                                  BlockPos pos, BlockPos neighborPos) {
        if (direction == toOther(state) && !isOtherHalf(state, neighbor)) {
            return Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, direction, neighbor, level, pos, neighborPos);
    }

    @Override
    public void playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        // In creative the left half must go first without dropping its item.
        if (!level.isClientSide && player.isCreative() && state.getValue(PART) == Part.RIGHT) {
            BlockPos otherPos = pos.relative(toOther(state));
            BlockState other = level.getBlockState(otherPos);
            if (isOtherHalf(state, other)) {
                level.setBlock(otherPos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS);
                level.levelEvent(player, 2001, otherPos, Block.getId(other));
            }
        }
        super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return (state.getValue(PART) == Part.LEFT ? leftShapes : rightShapes).get(state.getValue(FACING));
    }

    @Override
    public BlockState mirror(BlockState state, Mirror mirror) {
        return mirror == Mirror.NONE ? state : super.mirror(state, mirror).cycle(PART);
    }

    public enum Part implements StringRepresentable {
        LEFT("left"),
        RIGHT("right");

        private final String name;

        Part(String name) {
            this.name = name;
        }

        @Override
        public String getSerializedName() {
            return name;
        }
    }
}
