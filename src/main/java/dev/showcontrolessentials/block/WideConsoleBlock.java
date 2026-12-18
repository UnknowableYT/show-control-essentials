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

import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** A console two blocks wide, built from parts. Left and right are as seen by the operator. */
public class WideConsoleBlock extends ConsoleBlock {
    public static final EnumProperty<Part> PART = EnumProperty.create("part", Part.class, Part.LEFT, Part.RIGHT);

    private final Map<Part, Map<Direction, VoxelShape>> partShapes = new EnumMap<>(Part.class);

    public WideConsoleBlock(ConsoleModel model) {
        super(model, properties().pushReaction(PushReaction.DESTROY));
        // A part's centre offset: the operator's right is -x for a north-facing console.
        List<Part> parts = parts();
        for (int i = 0; i < parts.size(); i++) {
            partShapes.put(parts.get(i), shapes(model, 1 - parts.size() / 2.0 + i));
        }
        registerDefaultState(defaultBlockState().setValue(part(), Part.LEFT));
    }

    /** The part property; overridden by wider consoles. Called from the constructor, so it must not use fields. */
    protected EnumProperty<Part> part() {
        return PART;
    }

    private List<Part> parts() {
        return List.copyOf(part().getPossibleValues());
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(part());
    }

    private int index(BlockState state) {
        return parts().indexOf(state.getValue(part()));
    }

    /** Position of part {@code i} of the console that {@code state} at {@code pos} belongs to. */
    private BlockPos partPos(BlockState state, BlockPos pos, int i) {
        return pos.relative(state.getValue(FACING).getCounterClockWise(), i - index(state));
    }

    private boolean isPart(BlockState state, BlockState other, int i) {
        return other.is(this) && other.getValue(FACING) == state.getValue(FACING) && index(other) == i;
    }

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = super.getStateForPlacement(context);
        Level level = context.getLevel();
        search:
        for (Part part : parts()) {
            BlockState candidate = state.setValue(part(), part);
            for (int i = 0; i < parts().size(); i++) {
                BlockPos other = partPos(candidate, context.getClickedPos(), i);
                if (i != index(candidate) && !(level.getWorldBorder().isWithinBounds(other)
                        && level.getBlockState(other).canBeReplaced(context))) {
                    continue search;
                }
            }
            return candidate;
        }
        return null;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        if (!level.isClientSide) {
            for (int i = 0; i < parts().size(); i++) {
                if (i != index(state)) {
                    level.setBlock(partPos(state, pos, i), state.setValue(part(), parts().get(i)), Block.UPDATE_ALL);
                }
            }
        }
    }

    @Override
    public BlockState updateShape(BlockState state, Direction direction, BlockState neighbor, LevelAccessor level,
                                  BlockPos pos, BlockPos neighborPos) {
        Direction right = state.getValue(FACING).getCounterClockWise();
        int i = index(state);
        if ((direction == right && i < parts().size() - 1 && !isPart(state, neighbor, i + 1))
                || (direction == right.getOpposite() && i > 0 && !isPart(state, neighbor, i - 1))) {
            return Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, direction, neighbor, level, pos, neighborPos);
    }

    @Override
    public void playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        // In creative the left part, which holds the drop, must go first without dropping its item.
        if (!level.isClientSide && player.isCreative() && index(state) > 0) {
            BlockPos otherPos = partPos(state, pos, 0);
            BlockState other = level.getBlockState(otherPos);
            if (isPart(state, other, 0)) {
                level.setBlock(otherPos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS);
                level.levelEvent(player, 2001, otherPos, Block.getId(other));
            }
        }
        super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return partShapes.get(state.getValue(part())).get(state.getValue(FACING));
    }

    @Override
    public BlockState mirror(BlockState state, Mirror mirror) {
        if (mirror == Mirror.NONE) {
            return state;
        }
        List<Part> parts = parts();
        return super.mirror(state, mirror).setValue(part(), parts.get(parts.size() - 1 - index(state)));
    }

    public enum Part implements StringRepresentable {
        LEFT("left"),
        CENTER("center"),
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
