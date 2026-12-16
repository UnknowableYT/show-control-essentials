package dev.showcontrolessentials.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

import java.util.EnumMap;
import java.util.Map;

/** A decorative, non-functional lighting console. Its operator side faces the player who places it. */
public class ConsoleBlock extends Block {
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;

    private final Map<Direction, VoxelShape> shapes;

    public ConsoleBlock(ConsoleModel model) {
        this(model, properties());
    }

    protected ConsoleBlock(ConsoleModel model, Properties properties) {
        super(properties);
        this.shapes = shapes(model, 0.5);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    protected static Properties properties() {
        return Properties.of()
                .mapColor(MapColor.COLOR_BLACK)
                .strength(1.5F, 6.0F)
                .sound(SoundType.METAL)
                .noOcclusion();
    }

    /**
     * Hitboxes for each facing, cut to this block.
     *
     * @param centerX where the middle of the console lies along x for the north-facing block
     */
    protected static Map<Direction, VoxelShape> shapes(ConsoleModel model, double centerX) {
        Map<Direction, VoxelShape> result = new EnumMap<>(Direction.class);
        for (Direction facing : Direction.Plane.HORIZONTAL) {
            VoxelShape shape = Shapes.empty();
            for (double[] b : model.boxes()) {
                double x0 = clamp(b[0] + centerX);
                double y0 = clamp(b[1]);
                double z0 = clamp(b[2] + 0.5);
                double x1 = clamp(b[3] + centerX);
                double y1 = clamp(b[4]);
                double z1 = clamp(b[5] + 0.5);
                if (x1 - x0 < 1.0E-3 || y1 - y0 < 1.0E-3 || z1 - z0 < 1.0E-3) {
                    continue;
                }
                VoxelShape box = switch (facing) {
                    case EAST -> Shapes.box(1 - z1, y0, x0, 1 - z0, y1, x1);
                    case SOUTH -> Shapes.box(1 - x1, y0, 1 - z1, 1 - x0, y1, 1 - z0);
                    case WEST -> Shapes.box(z0, y0, 1 - x1, z1, y1, 1 - x0);
                    default -> Shapes.box(x0, y0, z0, x1, y1, z1);
                };
                shape = Shapes.joinUnoptimized(shape, box, BooleanOp.OR);
            }
            result.put(facing, shape.optimize());
        }
        return result;
    }

    private static double clamp(double value) {
        return Math.max(0, Math.min(1, value));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes.get(state.getValue(FACING));
    }

    @Override
    public boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) {
        return true;
    }

    @Override
    public BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    public BlockState mirror(BlockState state, Mirror mirror) {
        return state.setValue(FACING, mirror.mirror(state.getValue(FACING)));
    }
}
