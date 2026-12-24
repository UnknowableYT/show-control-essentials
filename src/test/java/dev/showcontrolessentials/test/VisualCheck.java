package dev.showcontrolessentials.test;

import dev.showcontrolessentials.MidiInterfaceMod;
import dev.showcontrolessentials.block.WideConsoleBlock;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Difficulty;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

/** Dev only: run with "gradlew runVisual". */
@Mod.EventBusSubscriber(modid = MidiInterfaceMod.MOD_ID, value = Dist.CLIENT)
public final class VisualCheck {
    private static final String[] IDS = {"grandma2_ultra_light", "grandma2_light", "grandma2_full_size",
            "grandma3_light", "grandma3_full_size", "grandma3_compact_xt", "grandma1_light"};
    private static int ticks = -1;

    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent event) {
        if (!Boolean.getBoolean("sce.visual") || event.phase != TickEvent.Phase.END) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (ticks < 0) {
            if (mc.screen instanceof TitleScreen && mc.getOverlay() == null) {
                ticks = 0;
                mc.options.pauseOnLostFocus = false;
                mc.options.hideGui = true;
                GameRules rules = new GameRules();
                rules.getRule(GameRules.RULE_DAYLIGHT).set(false, null);
                mc.createWorldOpenFlows().createFreshLevel("visual" + System.currentTimeMillis(),
                        new LevelSettings("visual", GameType.SPECTATOR, false, Difficulty.PEACEFUL, true, rules, WorldDataConfiguration.DEFAULT),
                        new WorldOptions(0, false, false), access -> access.registryOrThrow(Registries.WORLD_PRESET)
                                .getHolderOrThrow(WorldPresets.FLAT).value().createWorldDimensions());
            }
            return;
        }
        if (mc.level == null || mc.player == null || mc.getSingleplayerServer() == null) {
            return;
        }
        ticks++;
        int shots = IDS.length * 2;
        if (ticks == 20) {
            mc.getSingleplayerServer().execute(() -> {
                ServerLevel level = mc.getSingleplayerServer().overworld();
                level.setDayTime(6000);
                for (int i = 0; i < shots; i++) {
                    place(level, i);
                }
            });
        }
        int t = ticks - 100;
        if (t >= 0 && t / 30 < shots) {
            int i = t / 30;
            if (t % 30 == 0) {
                BlockPos p = pos(i);
                mc.getSingleplayerServer().execute(() -> mc.getSingleplayerServer().getPlayerList().getPlayers().get(0)
                        .connection.teleport(p.getX() - 0.5, p.getY() + 0.1, p.getZ() - 1.9, 0, 42));
            } else if (t % 30 == 25) {
                Screenshot.grab(mc.gameDirectory, IDS[i / 2] + (i % 2 == 0 ? "" : "_open") + ".png", mc.getMainRenderTarget(), c -> { });
            }
        } else if (t > 0) {
            mc.stop();
        }
    }

    private static BlockPos pos(int i) {
        return new BlockPos(i * 6, -57, 8);
    }

    private static void place(ServerLevel level, int i) {
        var block = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(MidiInterfaceMod.MOD_ID, IDS[i / 2]));
        BlockState state = block.defaultBlockState().setValue(WideConsoleBlock.FACING, Direction.NORTH);
        for (var drawer : WideConsoleBlock.DRAWERS) {
            if (state.hasProperty(drawer)) {
                state = state.setValue(drawer, i % 2 == 1);
            }
        }
        BlockPos left = pos(i);
        for (int x = -3; x < 2; x++) {
            level.setBlock(left.offset(x, -1, 0), Blocks.SMOOTH_STONE.defaultBlockState(), 3);
        }
        level.setBlock(left, state, 3);
        block.setPlacedBy(level, left, state, null, ItemStack.EMPTY);
    }
}
