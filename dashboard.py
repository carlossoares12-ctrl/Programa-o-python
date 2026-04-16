import tkinter as tk
import customtkinter as ctk
import psutil
import platform
import cpuinfo
import GPUtil
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import collections

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class TechDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SISTEMA DE MONITORAMENTO AVANÇADO")
        self.geometry("1100x800")

        self.cpu_data = collections.deque([0] * 20, maxlen=20)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.logo = ctk.CTkLabel(self.sidebar, text="SYSTEM OS", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo.grid(row=0, column=0, padx=20, pady=20)

        info = cpuinfo.get_cpu_info()
        cpu_name = info.get('brand_raw', "Desconhecido")
        ram_total = round(psutil.virtual_memory().total / (1024 ** 3), 2)

        try:
            gpus = GPUtil.getGPUs()
            gpu_name = gpus[0].name if gpus else "Vídeo Integrado"
        except Exception:
            gpu_name = "Não Detectada"

        specs_text = (
            f"PROCESSADOR:\n{cpu_name}\n\n"
            f"NÚCLEOS: {psutil.cpu_count(logical=True)}\n\n"
            f"MEMÓRIA RAM:\n{ram_total} GB\n\n"
            f"PLACA DE VÍDEO:\n{gpu_name}\n\n"
            f"SISTEMA:\n{platform.system()} {platform.release()}"
        )

        self.info_label = ctk.CTkLabel(self.sidebar, text=specs_text, justify="left", font=ctk.CTkFont(size=12))
        self.info_label.grid(row=1, column=0, padx=20, pady=10)

        # --- Área Principal ---
        self.main_frame = ctk.CTkScrollableFrame(self, corner_radius=15)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.cpu_usage_label = ctk.CTkLabel(self.main_frame, text="STATUS GERAL DO SISTEMA",
                                            font=ctk.CTkFont(size=22, weight="bold"))
        self.cpu_usage_label.pack(pady=10)

        # Frame para os Núcleos
        self.cores_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.cores_frame.pack(fill="x", padx=10, pady=10)

        self.core_progress_bars = []
        num_cores = psutil.cpu_count(logical=True)

        # Criar barras para cada núcleo
        for i in range(num_cores):
            lbl = ctk.CTkLabel(self.cores_frame, text=f"Core {i}", font=ctk.CTkFont(size=10))
            lbl.grid(row=i // 4, column=(i % 4) * 2, padx=5, pady=2)

            bar = ctk.CTkProgressBar(self.cores_frame, width=100, height=8)
            bar.grid(row=i // 4, column=(i % 4) * 2 + 1, padx=5, pady=2)
            bar.set(0)
            self.core_progress_bars.append(bar)

        # Monitor de RAM
        self.ram_label = ctk.CTkLabel(self.main_frame, text="USO DE RAM", font=ctk.CTkFont(size=14))
        self.ram_label.pack(pady=(20, 0))
        self.ram_bar = ctk.CTkProgressBar(self.main_frame, width=500, progress_color="purple")
        self.ram_bar.pack(pady=10)

        # Gráfico Histórico
        self.fig = Figure(figsize=(5, 3), dpi=100, facecolor='#2b2b2b')
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#1e1e1e')
        self.ax.tick_params(colors='white')
        self.line, = self.ax.plot(self.cpu_data, color='#1f538d', linewidth=2)
        self.ax.set_ylim(0, 100)
        self.ax.set_title("Histórico de Carga (Média %)", color="white", fontsize=10)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.main_frame)
        self.canvas.get_tk_widget().pack(pady=20, fill="both", expand=True)

        self.update_stats()

    def update_stats(self):
        # Uso por núcleo
        cores_usage = psutil.cpu_percent(percpu=True)
        for i, usage in enumerate(cores_usage):
            if i < len(self.core_progress_bars):
                self.core_progress_bars[i].set(usage / 100)

        # Uso geral
        avg_cpu = sum(cores_usage) / len(cores_usage)
        ram_usage = psutil.virtual_memory().percent

        self.ram_bar.set(ram_usage / 100)
        self.ram_label.configure(text=f"USO DE RAM: {ram_usage}%")

        self.cpu_data.append(avg_cpu)
        self.line.set_ydata(self.cpu_data)
        self.canvas.draw()

        self.after(1000, self.update_stats)


if __name__ == "__main__":
    app = TechDashboard()
    app.mainloop()

