# PlatformIO runs this after every build (extra_scripts in platformio.ini). It leaves two files next to platformio.ini,
# named with the version in src/laser.h (LASER_FW_MAJOR, LASER_FW_MINOR, LASER_FW_PATCH in src/laser.h):
#   zekreet-laser-<version>.bin       the program only: what the app sends over Bluetooth (copy it to ../src/firmware/)
#   zekreet-laser-<version>-full.bin  bootloader + partition table + program, for USB: flash it at 0x0 from Chrome
import os
import re
import shutil

Import("env")  # noqa: F821 (PlatformIO provides it)


def version():
    src = open(os.path.join(env.subst("$PROJECT_SRC_DIR"), "laser.h")).read()
    part = lambda k: re.search(r"#define\s+LASER_%s\s+(\d+)" % k, src).group(1)
    return "%s.%s.%s" % (part("FW_MAJOR"), part("FW_MINOR"), part("FW_PATCH"))


def make_bins(source, target, env):
    v, out, prog = version(), env.subst("$PROJECT_DIR"), target[0].get_abspath()
    app = os.path.join(out, "zekreet-laser-%s.bin" % v)
    full = os.path.join(out, "zekreet-laser-%s-full.bin" % v)
    shutil.copyfile(prog, app)
    # the same pieces at the same places as "pio run -t upload" writes them
    images = []
    for offset, path in env.get("FLASH_EXTRA_IMAGES", []):
        images += [offset, '"%s"' % env.subst(path)]
    images += [env.subst("$ESP32_APP_OFFSET"), '"%s"' % prog]
    cmd = ['"$PYTHONEXE"', '"$OBJCOPY"', "--chip", env.subst("$BOARD_MCU"), "merge_bin", "-o", '"%s"' % full,
           "--flash_mode", "${__get_board_flash_mode(__env__)}", "--flash_freq", "${__get_board_f_image(__env__)}",
           "--flash_size", env.BoardConfig().get("upload.flash_size", "4MB")] + images
    env.Execute(env.VerboseAction(" ".join(cmd), "Writing zekreet-laser-%s-full.bin" % v))
    print("Firmware %s: %s (for the app) and %s (for USB)" % (v, os.path.basename(app), os.path.basename(full)))


env.AddPostAction("$BUILD_DIR/${PROGNAME}.bin", make_bins)  # noqa: F821
