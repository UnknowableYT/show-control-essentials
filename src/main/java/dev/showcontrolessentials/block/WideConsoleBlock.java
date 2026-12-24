package dev.showcontrolessentials.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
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
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * A console two blocks wide, built from parts; wider ones extend it. Left and right are as seen by the operator.
 *
 * <p>Right-clicking a console that has drawers opens or shuts the one nearest to the click. Every
 * part holds the state of all drawers, because one drawer can lie across several blocks.</p>
 */
public class WideConsoleBlock extends ConsoleBlock {
    public static final EnumProperty<Part> PART = EnumProperty.create("part", Part.class, Part.LEFT, Part.RIGHT);

    /** True while the drawer is open; drawer 1 is the operator's leftmost. */
    public static final List<BooleanProperty> DRAWERS = List.of(BooleanProperty.create("drawer_1"),
            BooleanProperty.create("drawer_2"), BooleanProperty.create("drawer_3"));

    /** Hands the model to createBlockStateDefinition, which runs before any field is set. */
    private static final ThreadLocal<ConsoleModel> CONSTRUCTING = new ThreadLocal<>();

    private final ConsoleModel model;
    /** Shapes by part and by which drawers are open (bit i for drawer i). */
    private final Map<Part, List<Map<Direction, VoxelShape>>> partShapes = new EnumMap<>(Part.class);

    public WideConsoleBlock(ConsoleModel model) {
        super(model, constructing(model));
        CONSTRUCTING.remove();
        this.model = model;
        // A part's centre offset: the operator's right is -x for a north-facing console.
        List<Part> parts = parts();
        for (int i = 0; i < parts.size(); i++) {
            List<Map<Direction, VoxelShape>> byDrawers = new ArrayList<>();
            for (int mask = 0; mask < 1 << model.drawers().size(); mask++) {
                List<double[][]> boxes = new ArrayList<>(List.<double[][]>of(model.boxes()));
                List<double[][]> open = new ArrayList<>();
                for (int d = 0; d < model.drawers().size(); d++) {
                    ConsoleModel.Drawer drawer = model.drawers().get(d);
                    if ((mask >> d & 1) != 0) {
                        open.add(drawer.open());
                    } else {
                        boxes.add(drawer.closed());
                    }
                }
                byDrawers.add(shapes(boxes, open, centerX(parts.size(), i)));
            }
            partShapes.put(parts.get(i), byDrawers);
        }
        BlockState state = defaultBlockState().setValue(part(), Part.LEFT);
        for (int d = 0; d < model.drawers().size(); d++) {
            state = state.setValue(DRAWERS.get(d), false);
        }
        registerDefaultState(state);
    }

    private static Properties constructing(ConsoleModel model) {
        CONSTRUCTING.set(model);
        return properties().pushReaction(PushReaction.DESTROY);
    }

    private static double centerX(int parts, int index) {
        return 1 - parts / 2.0 + index;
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
        for (int d = 0; d < CONSTRUCTING.get().drawers().size(); d++) {
            builder.add(DRAWERS.get(d));
        }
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
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
                                 BlockHitResult hit) {
        if (model.drawers().isEmpty()) {
            return super.use(state, level, pos, player, hand, hit);
        }
        if (!level.isClientSide) {
            int drawer = drawerAt(state, pos, hit.getLocation());
            boolean open = !state.getValue(DRAWERS.get(drawer));
            for (int i = 0; i < parts().size(); i++) {
                BlockPos other = partPos(state, pos, i);
                BlockState part = level.getBlockState(other);
                if (isPart(state, part, i)) {
                    level.setBlock(other, part.setValue(DRAWERS.get(drawer), open), Block.UPDATE_ALL);
                }
            }
            level.playSound(null, pos, open ? SoundEvents.BARREL_OPEN : SoundEvents.BARREL_CLOSE, SoundSource.BLOCKS,
                    0.5F, 1.2F + level.random.nextFloat() * 0.1F);
            level.gameEvent(player, open ? GameEvent.BLOCK_OPEN : GameEvent.BLOCK_CLOSE, pos);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    /** The drawer under the click, or the nearest one when the click is beside them all. */
    private int drawerAt(BlockState state, BlockPos pos, Vec3 hit) {
        double wx = hit.x - pos.getX();
        double wz = hit.z - pos.getZ();
        double x = switch (state.getValue(FACING)) {
            case EAST -> wz;
            case SOUTH -> 1 - wx;
            case WEST -> 1 - wz;
            default -> wx;
        } - centerX(parts().size(), index(state));
        int best = 0;
        double bestDistance = Double.MAX_VALUE;
        for (int d = 0; d < model.drawers().size(); d++) {
            ConsoleModel.Drawer drawer = model.drawers().get(d);
            double distance = Math.max(0, Math.max(drawer.x0() - x, x - drawer.x1()));
            if (distance < bestDistance) {
                best = d;
                bestDistance = distance;
            }
        }
        return best;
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
        int mask = 0;
        for (int d = 0; d < model.drawers().size(); d++) {
            if (state.getValue(DRAWERS.get(d))) {
                mask |= 1 << d;
            }
        }
        return partShapes.get(state.getValue(part())).get(mask).get(state.getValue(FACING));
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
        CENTER_LEFT("center_left"),
        CENTER("center"),
        CENTER_RIGHT("center_right"),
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
