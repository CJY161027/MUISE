import tkinter as tk
from tkinter import messagebox, filedialog
import os
import shutil
import sys
import ctypes
import subprocess
import winreg
import time

class InstallerWizard:
    APP_NAME = "音频控制器"
    APP_EXE = "音频控制器.exe"
    APP_ICO = "app_icon.ico"
    UNINSTALLER = "卸载向导.exe"
    REGISTRY_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\音频控制器"
    VERSION = "7.5.5"
    PUBLISHER = "音频控制器团队"
    URL_INFO = "https://example.com"

    @staticmethod
    def get_desktop_path():
        CSIDL_DESKTOP = 0x0000
        buf = ctypes.create_unicode_buffer(260)
        ctypes.windll.shell32.SHGetFolderPathW(None, CSIDL_DESKTOP, None, 0, buf)
        return buf.value

    @staticmethod
    def get_start_menu_path():
        CSIDL_STARTMENU = 0x000B
        buf = ctypes.create_unicode_buffer(260)
        ctypes.windll.shell32.SHGetFolderPathW(None, CSIDL_STARTMENU, None, 0, buf)
        return buf.value

    @staticmethod
    def get_program_files():
        return os.environ.get("ProgramFiles", r"C:\Program Files")

    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"安装 - {self.APP_NAME}")
        self.root.geometry("680x520")
        self.root.resizable(False, False)
        self.root.configure(bg="#ffffff")
        self.root.iconbitmap("app_icon.ico") if os.path.exists("app_icon.ico") else None

        self.current_step = 0
        self.total_steps = 5
        self.install_path = os.path.join(os.environ.get("ProgramFiles", "C:\\Program Files"), self.APP_NAME)
        self.create_desktop_shortcut = tk.BooleanVar(value=True)
        self.create_start_menu = tk.BooleanVar(value=True)

        self.setup_ui()

    def setup_ui(self):
        self.header_frame = tk.Frame(self.root, bg="#2563eb", height=60)
        self.header_frame.pack(fill=tk.X)
        
        self.header_content = tk.Frame(self.header_frame, bg="#2563eb")
        self.header_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        
        self.header_icon = tk.Label(self.header_content, text="🎵", font=("Arial", 28), bg="#2563eb", fg="#ffffff")
        self.header_icon.pack(side=tk.LEFT, padx=(0, 15))
        
        self.header_info = tk.Frame(self.header_content, bg="#2563eb")
        self.header_info.pack(side=tk.LEFT, fill=tk.Y)
        
        self.header_title = tk.Label(self.header_info, text=self.APP_NAME, font=("Arial", 14, "bold"), bg="#2563eb", fg="#ffffff")
        self.header_title.pack(anchor="w")
        
        self.header_subtitle = tk.Label(self.header_info, text="专业音频管理工具", font=("Arial", 10), bg="#2563eb", fg="#e0e7ff")
        self.header_subtitle.pack(anchor="w")

        self.main_content = tk.Frame(self.root, bg="#ffffff")
        self.main_content.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        self.step_title = tk.Label(self.main_content, text="", font=("Arial", 16, "bold"),
                                   bg="#ffffff", fg="#1f2937")
        self.step_title.pack(anchor="w", pady=(0, 8))

        self.step_desc = tk.Label(self.main_content, text="", font=("Arial", 11),
                                  bg="#ffffff", fg="#6b7280", wraplength=600)
        self.step_desc.pack(anchor="w", pady=(0, 20))

        self.content_frame = tk.Frame(self.main_content, bg="#ffffff", width=600, height=260)
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        self.content_frame.pack_propagate(False)

        self.footer_frame = tk.Frame(self.root, bg="#f3f4f6", height=60)
        self.footer_frame.pack(fill=tk.X)

        self.footer_content = tk.Frame(self.footer_frame, bg="#f3f4f6")
        self.footer_content.pack(fill=tk.BOTH, expand=True, padx=25, pady=12)

        self.progress_frame = tk.Frame(self.footer_content, bg="#f3f4f6")
        self.progress_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.progress_canvas = tk.Canvas(self.progress_frame, height=8, bg="#d1d5db", highlightthickness=0)
        self.progress_canvas.pack(fill=tk.X)
        self.progress_bar = self.progress_canvas.create_rectangle(0, 0, 0, 8, fill="#2563eb", outline="")

        self.step_text = tk.Label(self.progress_frame, text="", font=("Arial", 9),
                                  bg="#f3f4f6", fg="#6b7280")
        self.step_text.pack(anchor="w", pady=(5, 0))

        self.btn_frame = tk.Frame(self.footer_content, bg="#f3f4f6")
        self.btn_frame.pack(side=tk.RIGHT)

        self.back_btn = tk.Button(self.btn_frame, text="< 上一步", command=self.go_back,
                                  bg="#e5e7eb", fg="#374151", font=("Arial", 10),
                                  width=10, bd=0, padx=15, pady=6, cursor="hand2")
        self.back_btn.pack(side=tk.LEFT, padx=5)

        self.next_btn = tk.Button(self.btn_frame, text="下一步 >", command=self.go_next,
                                  bg="#2563eb", fg="#ffffff", font=("Arial", 10),
                                  width=10, bd=0, padx=15, pady=6, cursor="hand2")
        self.next_btn.pack(side=tk.LEFT, padx=5)

        self.cancel_btn = tk.Button(self.btn_frame, text="取消", command=self.cancel,
                                    bg="#f3f4f6", fg="#6b7280", font=("Arial", 10),
                                    width=8, bd=0, padx=15, pady=6, cursor="hand2")
        self.cancel_btn.pack(side=tk.LEFT, padx=5)

        self.show_step(0)

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_step(self, step):
        self.current_step = step
        self.clear_content()

        progress_width = 600 * (step + 1) / self.total_steps
        self.progress_canvas.coords(self.progress_bar, 0, 0, progress_width, 8)

        self.step_text.config(text=f"步骤 {step + 1} / {self.total_steps}")

        if step == 0:
            self.show_welcome()
        elif step == 1:
            self.show_license()
        elif step == 2:
            self.show_install_path()
        elif step == 3:
            self.show_shortcuts()
        elif step == 4:
            self.show_ready()

        self.back_btn.config(state="disabled" if step == 0 else "normal")
        self.next_btn.config(text="安装" if step == self.total_steps - 1 else "下一步 >")
        self.next_btn.config(state="normal")
        self.cancel_btn.config(state="normal")

    def show_welcome(self):
        self.step_title.config(text="欢迎使用安装向导")
        self.step_desc.config(text=f"本向导将帮助您在计算机上安装 {self.APP_NAME}。")

        welcome_frame = tk.Frame(self.content_frame, bg="#ffffff")
        welcome_frame.pack(fill=tk.BOTH, expand=True)

        icon_frame = tk.Frame(welcome_frame, bg="#eff6ff", width=120, height=120, borderwidth=1, relief="solid")
        icon_frame.pack(pady=30)
        icon_frame.pack_propagate(False)
        
        tk.Label(icon_frame, text="🎵", font=("Arial", 50), bg="#eff6ff", fg="#2563eb").pack(pady=35)

        tk.Label(welcome_frame, text=self.APP_NAME, font=("Arial", 22, "bold"),
                 bg="#ffffff", fg="#1f2937").pack()
        tk.Label(welcome_frame, text=f"版本 {self.VERSION}", font=("Arial", 12),
                 bg="#ffffff", fg="#6b7280").pack(pady=5)
        tk.Label(welcome_frame, text="专业的音频管理工具，支持麦克风监听、蓝牙连接、音乐播放",
                 font=("Arial", 11), bg="#ffffff", fg="#4b5563").pack(pady=10)

    def show_license(self):
        self.step_title.config(text="许可协议")
        self.step_desc.config(text="请阅读以下许可协议条款。您必须接受这些条款才能继续安装。")

        license_text = """音频控制器软件许可协议

版权所有 (c) 2026

特此免费向任何获得本软件和相关文档文件（"软件"）的人提供
使用本软件的许可，包括不受限制的权利：
使用、复制、修改、合并、发布、分发、再许可和/或销售本软件的副本。

本软件按"原样"提供，不提供任何形式的明示或暗示保证，
包括但不限于对适销性、特定用途适用性和非侵权性的保证。

作者或版权持有人不对因本软件或使用或其他与本软件有关的事项
而引起的任何索赔、损害或其他责任负责。

请仔细阅读以上许可协议条款。如果您接受所有条款，
请点击"下一步"继续安装。"""

        text_widget = tk.Text(self.content_frame, font=("Arial", 10), wrap=tk.WORD,
                             height=16, bd=1, relief="solid", fg="#374151",
                             bg="#ffffff")
        text_widget.pack(fill=tk.BOTH, expand=True, padx=2)
        text_widget.insert("1.0", license_text)
        text_widget.config(state="disabled")

        scrollbar = tk.Scrollbar(text_widget, command=text_widget.yview, bg="#e5e7eb")
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)

    def show_install_path(self):
        self.step_title.config(text="选择安装位置")
        self.step_desc.config(text="选择要将程序安装到哪个文件夹。")

        path_frame = tk.Frame(self.content_frame, bg="#ffffff")
        path_frame.pack(fill=tk.BOTH, expand=True, pady=40)

        tk.Label(path_frame, text="目标文件夹:", font=("Arial", 11, "bold"),
                 bg="#ffffff", fg="#1f2937").pack(anchor="w", pady=(0, 12))

        entry_frame = tk.Frame(path_frame, bg="#ffffff")
        entry_frame.pack(fill=tk.X, pady=(0, 12))

        self.path_var = tk.StringVar(value=self.install_path)
        path_entry = tk.Entry(entry_frame, textvariable=self.path_var, font=("Arial", 11),
                              bd=1, relief="solid", width=60)
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 12))

        browse_btn = tk.Button(entry_frame, text="浏览...", command=self.browse_folder,
                              bg="#f3f4f6", fg="#374151", font=("Arial", 10),
                              bd=1, relief="solid", padx=20, cursor="hand2")
        browse_btn.pack(side=tk.RIGHT)

        tk.Label(path_frame, text="点击\"浏览\"选择其他位置，或直接在上方输入目标文件夹路径。",
                 font=("Arial", 10), bg="#ffffff", fg="#6b7280").pack(anchor="w")

        if os.path.exists(self.install_path):
            warning_frame = tk.Frame(path_frame, bg="#fef3c7", borderwidth=1, relief="solid")
            warning_frame.pack(fill=tk.X, pady=(20, 0))
            warning_frame.pack_propagate(False)
            warning_frame.config(height=40)
            warning_content = tk.Frame(warning_frame, bg="#fef3c7")
            warning_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
            tk.Label(warning_content, text="⚠️", font=("Arial", 14), bg="#fef3c7").pack(side=tk.LEFT, padx=(0, 10))
            tk.Label(warning_content, text=f"文件夹已存在，将覆盖原有文件。",
                     font=("Arial", 10), bg="#fef3c7", fg="#d97706").pack(side=tk.LEFT)

    def browse_folder(self):
        folder = filedialog.askdirectory(initialdir=self.install_path)
        if folder:
            self.install_path = folder
            self.path_var.set(folder)

    def show_shortcuts(self):
        self.step_title.config(text="创建快捷方式")
        self.step_desc.config(text="选择您希望创建快捷方式的位置。")

        shortcuts_frame = tk.Frame(self.content_frame, bg="#ffffff")
        shortcuts_frame.pack(fill=tk.BOTH, expand=True, pady=50)

        desktop_cb = tk.Checkbutton(shortcuts_frame, text="在桌面创建快捷方式",
                                    variable=self.create_desktop_shortcut,
                                    font=("Arial", 12), bg="#ffffff", fg="#1f2937",
                                    selectcolor="#eff6ff", bd=0)
        desktop_cb.pack(anchor="w", pady=10)

        startmenu_cb = tk.Checkbutton(shortcuts_frame, text="在开始菜单创建快捷方式",
                                      variable=self.create_start_menu,
                                      font=("Arial", 12), bg="#ffffff", fg="#1f2937",
                                      selectcolor="#eff6ff", bd=0)
        startmenu_cb.pack(anchor="w", pady=10)

        tk.Label(shortcuts_frame, text="快捷方式可以让您快速启动程序。",
                 font=("Arial", 11), bg="#ffffff", fg="#6b7280").pack(anchor="w", pady=(30, 0))

    def show_ready(self):
        self.step_title.config(text="准备安装")
        self.step_desc.config(text="安装向导已准备好在您的计算机上安装程序。")

        ready_frame = tk.Frame(self.content_frame, bg="#ffffff")
        ready_frame.pack(fill=tk.BOTH, expand=True, pady=30)

        info_box = tk.Frame(ready_frame, bg="#f9fafb", borderwidth=1, relief="solid")
        info_box.pack(fill=tk.X, padx=5)

        info_items = [
            ("目标位置:", self.install_path),
            ("桌面快捷方式:", "是" if self.create_desktop_shortcut.get() else "否"),
            ("开始菜单快捷方式:", "是" if self.create_start_menu.get() else "否"),
        ]

        for i, (label, value) in enumerate(info_items):
            row = tk.Frame(info_box, bg="#ffffff" if i % 2 == 0 else "#f9fafb")
            row.pack(fill=tk.X)
            row_content = tk.Frame(row, bg=row.cget("bg"))
            row_content.pack(fill=tk.X, padx=15, pady=10)
            tk.Label(row_content, text=label, font=("Arial", 11, "bold"),
                     bg=row.cget("bg"), fg="#374151", width=20, anchor="w").pack(side=tk.LEFT)
            tk.Label(row_content, text=value, font=("Arial", 11),
                     bg=row.cget("bg"), fg="#2563eb").pack(side=tk.LEFT)

        tip_frame = tk.Frame(ready_frame, bg="#dcfce7")
        tip_frame.pack(fill=tk.X, pady=(20, 0))
        tip_frame.pack_propagate(False)
        tip_frame.config(height=45)
        tip_content = tk.Frame(tip_frame, bg="#dcfce7")
        tip_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        tk.Label(tip_content, text="✅", font=("Arial", 14), bg="#dcfce7").pack(side=tk.LEFT, padx=(0, 10))
        tk.Label(tip_content, text="点击\"安装\"开始安装过程。",
                 font=("Arial", 11), bg="#dcfce7", fg="#059669").pack(side=tk.LEFT)

    def go_back(self):
        if self.current_step > 0:
            self.show_step(self.current_step - 1)

    def go_next(self):
        if self.current_step < self.total_steps - 1:
            self.show_step(self.current_step + 1)
        else:
            self.do_install()

    def do_install(self):
        self.next_btn.config(state="disabled")
        self.back_btn.config(state="disabled")
        self.cancel_btn.config(state="disabled")

        self.step_title.config(text="正在安装...")
        self.step_desc.config(text=f"安装程序正在安装 {self.APP_NAME} 到您的电脑中，请稍等。")

        self.clear_content()
        install_frame = tk.Frame(self.content_frame, bg="#ffffff")
        install_frame.pack(fill=tk.BOTH, expand=True)

        self.install_status = tk.Label(install_frame, text="正在准备安装...",
                                       font=("Arial", 12), bg="#ffffff", fg="#374151")
        self.install_status.pack(pady=20)

        self.file_path_label = tk.Label(install_frame, text="",
                                       font=("Arial", 10), bg="#ffffff", fg="#6b7280",
                                       wraplength=550)
        self.file_path_label.pack(pady=5)

        self.progress_canvas = tk.Canvas(install_frame, width=550, height=24,
                                         bg="#e5e7eb", highlightthickness=0)
        self.progress_canvas.pack(pady=20)
        self.progress_rect = self.progress_canvas.create_rectangle(0, 0, 0, 24, fill="#2563eb", outline="")

        self.progress_text = tk.Label(install_frame, text="0%", font=("Arial", 10),
                                      bg="#ffffff", fg="#6b7280")
        self.progress_text.pack()

        self.root.update()

        try:
            os.makedirs(self.install_path, exist_ok=True)
            self.update_progress(5, "正在准备安装...", "")

            if getattr(sys, 'frozen', False):
                bundle_dir = sys._MEIPASS
                script_dir = os.path.dirname(os.path.abspath(sys.executable))
            else:
                bundle_dir = os.path.dirname(os.path.abspath(__file__))
                script_dir = bundle_dir

            exe_source = os.path.join(bundle_dir, self.APP_EXE)
            if not os.path.exists(exe_source):
                exe_source = os.path.join(script_dir, self.APP_EXE)
            if not os.path.exists(exe_source):
                exe_source = os.path.join(script_dir, "dist", self.APP_EXE)
            if not os.path.exists(exe_source):
                exe_source = os.path.join(os.getcwd(), "dist", self.APP_EXE)

            exe_dest = os.path.join(self.install_path, self.APP_EXE)

            if os.path.exists(exe_source):
                self.update_progress(10, "正在复制主程序...", exe_source)
                shutil.copy2(exe_source, exe_dest)
            else:
                raise FileNotFoundError(f"找不到主程序文件: {exe_source}")

            self.update_progress(30, "正在复制图标文件...", "app_icon.ico")

            ico_source = os.path.join(bundle_dir, self.APP_ICO)
            if not os.path.exists(ico_source):
                ico_source = os.path.join(script_dir, self.APP_ICO)
            if not os.path.exists(ico_source):
                ico_source = os.path.join(os.getcwd(), self.APP_ICO)

            ico_dest = os.path.join(self.install_path, self.APP_ICO)
            if os.path.exists(ico_source):
                shutil.copy2(ico_source, ico_dest)

            self.update_progress(40, "正在复制数据文件...", "codes.json")

            codes_source = os.path.join(bundle_dir, "codes.json")
            if not os.path.exists(codes_source):
                codes_source = os.path.join(script_dir, "codes.json")
            if not os.path.exists(codes_source):
                codes_source = os.path.join(os.getcwd(), "codes.json")
            codes_dest = os.path.join(self.install_path, "codes.json")
            if os.path.exists(codes_source):
                shutil.copy2(codes_source, codes_dest)

            # 复制卸载向导
            self.update_progress(45, "正在复制卸载向导...", self.UNINSTALLER)
            uninst_source = os.path.join(bundle_dir, self.UNINSTALLER)
            if not os.path.exists(uninst_source):
                uninst_source = os.path.join(script_dir, self.UNINSTALLER)
            if not os.path.exists(uninst_source):
                uninst_source = os.path.join(script_dir, "dist", self.UNINSTALLER)
            if not os.path.exists(uninst_source):
                uninst_source = os.path.join(os.getcwd(), "dist", self.UNINSTALLER)
            uninst_dest = os.path.join(self.install_path, self.UNINSTALLER)
            if os.path.exists(uninst_source):
                shutil.copy2(uninst_source, uninst_dest)

            self.update_progress(60, "正在创建快捷方式...", "")

            if self.create_desktop_shortcut.get():
                desktop = self.get_desktop_path()
                self.create_shortcut(desktop)
                self.update_progress(70, "正在创建桌面快捷方式...", desktop)

            if self.create_start_menu.get():
                start_menu = self.get_start_menu_path()
                program_dir = os.path.join(start_menu, "Programs", self.APP_NAME)
                os.makedirs(program_dir, exist_ok=True)
                self.create_shortcut(program_dir)
                self.update_progress(80, "正在创建开始菜单快捷方式...", program_dir)

            self.update_progress(90, "正在写入系统注册表...", "")
            self.write_registry()

            self.update_progress(95, "正在完成安装...", "")
            self.root.update()
            
            time.sleep(0.5)

            self.update_progress(100, "安装完成!", "")
            
            self.show_complete()

        except Exception as e:
            messagebox.showerror("安装错误", f"安装过程中发生错误:\n{str(e)}")
            self.root.destroy()

    def update_progress(self, percentage, status, file_path=""):
        self.install_status.config(text=status)
        if file_path:
            self.file_path_label.config(text=file_path)
        else:
            self.file_path_label.config(text="")
        
        self.progress_canvas.coords(self.progress_rect, 0, 0, 550 * percentage / 100, 24)
        self.progress_text.config(text=f"{int(percentage)}%")
        self.root.update_idletasks()

    def create_shortcut(self, shortcut_dir):
        exe_path = os.path.join(self.install_path, self.APP_EXE)
        shortcut_path = os.path.join(shortcut_dir, f"{self.APP_NAME}.lnk")
        
        icon_path = os.path.join(self.install_path, self.APP_ICO)
        if not os.path.exists(icon_path):
            icon_path = exe_path
        
        ps_script = f'''
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("{shortcut_path}")
$Shortcut.TargetPath = "{exe_path}"
$Shortcut.WorkingDirectory = "{self.install_path}"
$Shortcut.Description = "{self.APP_NAME}"
$Shortcut.IconLocation = "{icon_path},0"
$Shortcut.Save()
'''
        
        try:
            result = subprocess.run(
                ["powershell", "-Command", ps_script],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0:
                print(f"创建快捷方式警告: {result.stderr}")
        except Exception as e:
            print(f"创建快捷方式失败: {e}")
            self._create_shortcut_vbs(shortcut_path, exe_path, icon_path)

    def _create_shortcut_vbs(self, shortcut_path, exe_path, icon_path):
        vbs_content = f'''Set WshShell = CreateObject("WScript.Shell")
Set oShellLink = WshShell.CreateShortcut("{shortcut_path}")
oShellLink.TargetPath = "{exe_path}"
oShellLink.WorkingDirectory = "{self.install_path}"
oShellLink.IconLocation = "{icon_path}"
oShellLink.Save
'''
        vbs_path = os.path.join(os.environ.get("TEMP", "."), "create_shortcut.vbs")
        try:
            with open(vbs_path, 'w', encoding='utf-8') as f:
                f.write(vbs_content)
            subprocess.run(["cscript", "//nologo", vbs_path], capture_output=True, timeout=10)
            os.remove(vbs_path)
        except Exception as e:
            print(f"VBS快捷方式创建失败: {e}")

    def write_registry(self):
        try:
            key = winreg.CreateKeyEx(
                winreg.HKEY_CURRENT_USER,
                self.REGISTRY_KEY,
                0,
                winreg.KEY_SET_VALUE
            )
            
            exe_path = os.path.join(self.install_path, self.APP_EXE)
            uninstall_exe = os.path.join(self.install_path, self.UNINSTALLER)
            uninstall_cmd = f'"{uninstall_exe}"'

            winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, self.APP_NAME)
            winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, self.VERSION)
            winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, self.PUBLISHER)
            winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, self.install_path)
            winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, exe_path)
            winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, uninstall_cmd)
            winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
            winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
            winreg.SetValueEx(key, "NoRemove", 0, winreg.REG_DWORD, 0)
            winreg.SetValueEx(key, "InstallDate", 0, winreg.REG_SZ, time.strftime("%Y%m%d"))
            
            winreg.CloseKey(key)
            print("注册表写入成功")
        except Exception as e:
            print(f"注册表写入失败: {e}")
            messagebox.showwarning("警告", f"注册表写入失败:\n{e}\n\n程序仍已安装成功。")

    def show_complete(self):
        self.clear_content()
        complete_frame = tk.Frame(self.content_frame, bg="#ffffff")
        complete_frame.pack(fill=tk.BOTH, expand=True)

        complete_icon = tk.Frame(complete_frame, bg="#dcfce7", width=100, height=100, borderwidth=1, relief="solid")
        complete_icon.pack(pady=30)
        complete_icon.pack_propagate(False)
        tk.Label(complete_icon, text="✓", font=("Arial", 50), bg="#dcfce7", fg="#059669").pack(pady=25)

        tk.Label(complete_frame, text="安装完成", font=("Arial", 22, "bold"),
                 bg="#ffffff", fg="#1f2937").pack()
        tk.Label(complete_frame, text=f"{self.APP_NAME} 已成功安装到您的计算机。",
                 font=("Arial", 12), bg="#ffffff", fg="#6b7280").pack(pady=5)

        self.launch_var = tk.BooleanVar(value=True)
        launch_cb = tk.Checkbutton(complete_frame, text=f"启动 {self.APP_NAME}",
                                   variable=self.launch_var, font=("Arial", 11),
                                   bg="#ffffff", fg="#374151", selectcolor="#eff6ff")
        launch_cb.pack(pady=20)

        self.next_btn.config(text="完成", command=self.finish_install)
        self.next_btn.config(state="normal")
        self.cancel_btn.config(state="disabled")

    def finish_install(self):
        if self.launch_var.get():
            try:
                os.startfile(os.path.join(self.install_path, self.APP_EXE))
            except:
                pass
        self.root.destroy()

    def cancel(self):
        if messagebox.askyesno("取消安装", "确定要取消安装吗？"):
            self.root.destroy()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    installer = InstallerWizard()
    installer.run()