package dev.showcontrolessentials.block;

import net.minecraft.world.level.block.state.properties.EnumProperty;

/** A console four blocks wide. */
public class QuadConsoleBlock extends WideConsoleBlock {
    public static final EnumProperty<Part> PART4 = EnumProperty.create("part", Part.class,
            Part.LEFT, Part.CENTER_LEFT, Part.CENTER_RIGHT, Part.RIGHT);

    public QuadConsoleBlock(ConsoleModel model) {
        super(model);
    }

    @Override
    protected EnumProperty<Part> part() {
        return PART4;
    }
}
