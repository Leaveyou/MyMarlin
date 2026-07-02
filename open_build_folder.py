Import("env")
import os, shutil, time, sys

def archive_and_open(source, target, env):
    build_dir   = env.subst("$BUILD_DIR")
    project_dir = env.subst("$PROJECT_DIR")
    progname    = env.subst("$PROGNAME")
    env_name    = env.subst("$PIOENV")

    now           = time.localtime()
    folder_name   = time.strftime("%Y-%m-%d_%H-%M-%S", now)
    readable_date = time.strftime("%Y-%m-%d %H:%M:%S", now)
    archive_dir   = os.path.join(build_dir, folder_name)
    os.makedirs(archive_dir, exist_ok=True)

    firmware_src = os.path.join(build_dir, f"{progname}.bin")
    config_files = [
        os.path.join(project_dir, "Marlin", "Configuration.h"),
        os.path.join(project_dir, "Marlin", "Configuration_adv.h"),
    ]
    files_to_copy = [firmware_src] + config_files

    print(f"\n>>> [archive_build] Archiving to: {archive_dir}")
    for src in files_to_copy:
        if os.path.isfile(src):
            shutil.copy2(src, archive_dir)
            print(f">>> [archive_build]   copied: {os.path.basename(src)}")
        else:
            print(f">>> [archive_build]   MISSING: {src}")

    build_info_path = os.path.join(archive_dir, "build_info.txt")
    with open(build_info_path, "w", encoding="utf-8") as build_info_file:
        build_info_file.write(f"Build date:   {readable_date}\n")
        build_info_file.write(f"Environment:  {env_name}\n")
        build_info_file.write(f"Firmware:     {progname}.bin\n")
    print(f">>> [archive_build]   created: build_info.txt")

    # Creează desktop.ini cu iconiță custom
    desktop_ini_path = os.path.join(archive_dir, "desktop.ini")
    desktop_ini_content = (
        "[.ShellClassInfo]\n"
        "IconResource=C:\\WINDOWS\\System32\\SHELL32.dll,110\n"
        "[ViewState]\n"
        "Mode=\n"
        "Vid=\n"
        "FolderType=Generic\n"
    )
    with open(desktop_ini_path, "w", encoding="utf-8") as desktop_ini_file:
        desktop_ini_file.write(desktop_ini_content)
    print(f">>> [archive_build]   created: desktop.ini")

    # Windows: marchează folderul ca system și desktop.ini ca hidden+system,
    # altfel iconița nu e aplicată
    if sys.platform == "win32":
        try:
            os.system(f'attrib +s "{archive_dir}"')
            os.system(f'attrib +h +s "{desktop_ini_path}"')
            print(">>> [archive_build]   applied system/hidden attributes")
        except Exception as attr_error:
            print(f">>> [archive_build]   attrib FAILED: {attr_error}")

    print(">>> [archive_build] done")

    # Deschide Explorer pe folderul părinte (build_dir)
    print(f">>> [archive_build] Opening: {build_dir}\n")
    if sys.platform == "win32":
        os.startfile(build_dir)
    elif sys.platform == "darwin":
        import subprocess; subprocess.Popen(["open", build_dir])
    else:
        import subprocess; subprocess.Popen(["xdg-open", build_dir])

env.AddPostAction(os.path.join("$BUILD_DIR", "${PROGNAME}.bin"), archive_and_open)