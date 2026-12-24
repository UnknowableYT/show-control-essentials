package dev.showcontrolessentials.block;

import net.minecraft.world.level.block.state.properties.EnumProperty;

/** A console three blocks wide: left, centre and right parts. */
public class TripleConsoleBlock extends WideConsoleBlock {
    public static final EnumProperty<Part> PART3 = EnumProperty.create("part", Part.class,
            Part.LEFT, Part.CENTER, Part.RIGHT);

    public TripleConsoleBlock(ConsoleModel model) {
        super(model);
    }

    @Override
    protected EnumProperty<Part> part() {
        return PART3;
    }
}
