from __future__ import annotations
import tkinter as tk
from tkinter import messagebox, filedialog, ttk, font
from typing import Optional

import gestor_archivos
from arbol_decision import ArbolDecision
from gestor_archivos import ErrorArchivoArbol, GestorArchivosJSON
from nodos import NodoPregunta, NodoRespuesta
class AppAdivina:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Adivina en que estoy pensando - Arbol Decision")
        self.root.geometry("960x540")
        self.root.minsize(580, 420)
        self.gestor_arch = GestorArchivosJSON()
        self.arbol = ArbolDecision()
        self.esp_confir_hoja = False
        self._config_estilos()
        self._constru_cont_princ()
        self.mostrar()

    def _config_estilos(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("Titulo.TLabel", font=("Arial", 18, "bold"), padding= 6)
        style.configure("Subtitulo.TLabel", font=("Arial", 11, "bold"), foreground= "#313945")
        style.configure("Pregunta.TLabel", font=("Arial", 14, "bold"), foreground= "#0e1626")
        style.configure("Info.TLabel", font=("Arial", 9), foreground= "#5c6573")
        style.configure("Accion.TButton", font=("Arial", 10, "bold"), padding= 8)
        style.configure("Si.TButton", font=("Arial", 11, "bold"), padding= 10)
        style.configure("No.TButton", font=("Arial", 11, "bold"), padding= 10)
    def _constru_cont_princ(self) -> None:
        self.cont = ttk.Frame(self.root, padding= 20)
        self.cont.pack(fill=tk.BOTH, expand=True)
        self.barra_estado = ttk.Label(
            self.root,
            text="Arbol por defecto cargado (Sin Archivo guardado aun)",
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(10, 4),
            style="Info.TLabel",
        )
        self.barra_estado.pack(side=tk.BOTTOM, fill=tk.X)
    def _limpiar_cont (self) -> None:
        for widget in self.cont.winfo_children():
            widget.destroy()
    def _act_barra_estado(self) -> None:
        stats= self.arbol.estats()
        origen = (
            self.gestor_arch.ruta_act
            if self.gestor_arch.ruta_act
            else "Arbol por defecto"
        )
        self.barra_estado.config(
            text=(
                f"Archivo: {origen} | "
                f"Nodos: {stats['nodos']} (Preguntas: {stats['preguntas']}, Hojas: {stats['hojas']})"
            )
        )
    def mostrar(self) -> None:
        self._limpiar_cont()
        self._act_barra_estado()
        ttk.Label(
            self.cont,
            text="Adivina en que estoy pensando",
            style="Titulo.TLabel",
        ).pack(pady=(10, 4))
        ttk.Label(
            self.cont,
            text="Juego con Arbol de decision",
            style="Subtitulo.TLabel",
        ).pack(pady=(0, 18))
        marco_instr = ttk.LabelFrame(
            self.cont, text="Instrucciones", padding= 15
        )
        marco_instr.pack(fill=tk.X, pady=10)
        instr = (
            "1. Piensa en un elemento.\n"
            "2. Responde solamente Si o No.\n"
            "3. Cuando el sistema llegue a una respuesta final, indicale si acerto.\n"
            "4. Si falla, enseñale la respuesta correcta y una pregunta para diferenciarla.\n"
            "5. Cada aprendizaje se guarda de forma automaticamente."
        )
        ttk.Label(marco_instr, text=instr, justify=tk.LEFT).pack(anchor=tk.W)
        marco_botones = ttk.LabelFrame(self.cont, padding= (0, 20))
        marco_botones.pack()
        ttk.Button(
            marco_botones,
            text="Iniciar partida",
            style="Accion.TButton",
            command=self.ini_part,
        ).grid(row=0, column=0, padx=8, pady=6)
        ttk.Button(
            marco_botones,
            text="Cargar Arbol desde JSON",
            style="Accion.TButton",
            command=self._carg_dialog,
        ).grid(row=0, column=1, padx= 8, pady=6)
        ttk.Button(
            marco_botones,
            text="Salir",
            style="Accion.TButton",
            command=self.root.quit,
        ).grid(row=0, column=2, padx= 8, pady=6)
    def _carg_dialog(self, volv_ini: bool = False) -> None:
        ruta = filedialog.askopenfilename(title="Seleccionar archivo de arbol de decision", filetypes=[("Archivos JSON", "*.json"), ("Todos los archivos", "*.*")])
        if not ruta:
            return
        try:
            self.arbol = self.gestor_arch.cargar_arbol(ruta)
            messagebox.showinfo("Arbol Cargado", "El arbol se cargo correctamente")
            self._act_barra_estado()
            if not volv_ini:
                self.ini_part()
            else:
                self.mostrar()
        except ErrorArchivoArbol as err:
            messagebox.showerror("Error al cargar el archivo", f"{err}\n\nSe usara el arbol por defecto")
            self.gestor_arch.ruta_act = None
            self.arbol = ArbolDecision()
            self._act_barra_estado()
            if not volv_ini:
                self.ini_part()
    def _guard_manual(self) -> None:
        ruta = self.gestor_arch.ruta_act
        if not ruta:
            ruta = filedialog.asksaveasfilename(
                title="Guardar archivo de arbol de decision",
                defaultextension=".json",
                filetypes=[("Archivos JSON", "*.json")],
            )
            if not ruta:
                return
        try:
            ruta_guard = self.gestor_arch.guardar_arbol(self.arbol, ruta)
            self._act_barra_estado()
            messagebox.showinfo("Arbol guardado con exito", f"Arbol guardado en:\n{ruta_guard}")
        except ErrorArchivoArbol as err:
            messagebox.showerror("Error al guardar el arbol", str(err))
    def ini_part(self) -> None:
        self.arbol.reiniciar_partida()
        self.esp_confir_hoja = False
        self._limpiar_cont()
        self._act_barra_estado()
        barra_sup = ttk.Frame(self.cont)
        barra_sup.pack(fill=tk.X, pady=(0,10))
        ttk.Button(barra_sup, text="Reiniciar partida", command=self.ini_part).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(barra_sup, text="Cargar JSON", command=lambda: self._carg_dialog(volv_ini=False)).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(barra_sup, text= "Inicio", command=self.mostrar).pack(side=tk.RIGHT)
        self.marco_jogo = ttk.LabelFrame(self.cont, text="Turno Actual", padding= 25)
        self.marco_jogo.pack(fill=tk.BOTH, expand=True, pady=10)
        self.lbl_tipo_turn = ttk.Label(self.marco_jogo, text="", style="Info.TLabel")
        self.lbl_tipo_turn.pack(anchor=tk.W, pady=(0, 8))
        self.lbl_preg = ttk.Label(self.marco_jogo, text="", style="Pregunta.TLabel", wraplength=560, justify=tk.LEFT)
        self.lbl_preg.pack(anchor=tk.W, pady=(0, 24))
        self.marco_resp = ttk.Frame(self.marco_jogo)
        self.marco_resp.pack(pady=10)
        self.btn_si = ttk.Button(self.marco_resp, text="Si", style="Si.TButton", width=14, command=lambda: self._proc_resp(True))
        self.btn_si.grid(row=0, column=0, padx= 12)
        self.btn_no = ttk.Button(self.marco_resp, text="No", style="No.TButton", width=14, command=lambda: self._proc_resp(False))
        self.btn_no.grid(row=0, column=1, padx= 12)
        self._rend_nodo_act()
    def _rend_nodo_act(self) -> None:
        nodo = self.arbol.nodo_actual
        if isinstance(nodo, NodoPregunta):
            self.esp_confir_hoja = False
            self.lbl_tipo_turn.config(text="Pregunta del arbol")
            self.lbl_preg.config(text=nodo.texto)
            self.btn_si.state(['!disabled'])
            self.btn_no.state(['!disabled'])
        elif isinstance(nodo, NodoRespuesta):
            self.esp_confir_hoja = True
            self.lbl_tipo_turn.config(text="Intento de adivinanza")
            self.lbl_preg.config(text=f"Estabas pensando en {nodo.texto}?")
    def _proc_resp(self, es_si: bool) -> None:
        nodo = self.arbol.nodo_actual
        if isinstance(nodo, NodoPregunta):
            self.arbol.responder(es_si)
            self._rend_nodo_act()
            return
        if isinstance(nodo, NodoRespuesta):
            if es_si:
                self._mostrar_victoria(nodo.texto)
            else:
                self._mostrar_form_aprend(nodo.texto)
    def _mostrar_victoria(self, resp_adiv: str) -> None:
        for widget in self.marco_resp.winfo_children():
            widget.destroy()
        self.lbl_tipo_turn.config(text="Victoria!!!")
        self.lbl_preg.config(text=f"Adivine que pensabas en {resp_adiv}")
        ttk.Button(self.marco_resp, text="Jugar de nuevo", style="Accion.TButton", command=self.ini_part).grid(row=0, column=0, padx= 10)
        ttk.Button(self.marco_resp, text="Salir", style="Accion.TButton", command=self.root.quit).grid(row=0, column=1, padx= 10)
    def _mostrar_form_aprend(self, resp_anterior: str) -> None:
        self._limpiar_cont()
        self._act_barra_estado()
        ttk.Label(self.cont, text="No logre adivinar, enseñame sobre lo que estabas pensando", style="Titulo.TLabel").pack(anchor=tk.W, pady=(0, 10))
        form = ttk.LabelFrame(self.cont, text="Nuevo conocimiento", padding= 15)
        form.pack(fill=tk.BOTH, expand=True)
        ttk.Label(form, text="En que estabas pensando?: ").pack(anchor=tk.W)
        entr_resp = ttk.Entry(form, width=55)
        entr_resp.pack(fill=tk.X, pady=(2,10))
        entr_resp.focus_set()
        ttk.Label(form, text=f"Escribe una pregunta que diferencie tu respuesta de '{resp_anterior}': ").pack(anchor=tk.W)
        entr_preg = ttk.Entry(form, width=55)
        entr_preg.pack(fill=tk.X, pady=(2,10))
        ttk.Label(form, text= "Tu nueva respuesta se contestaria con un si o un no?").pack(anchor=tk.W)
        selec_si_no: Optional[tk.StringVar] = tk.StringVar(value="")
        marco_radio= ttk.Frame(form)
        marco_radio.pack(anchor=tk.W, pady=(4,16))
        ttk.Radiobutton(marco_radio, text="Si", variable=selec_si_no, value="si").pack(side=tk.LEFT, padx=(0, 16))
        ttk.Radiobutton(marco_radio, text="No", variable=selec_si_no, value="no").pack(side=tk.LEFT)
        def guard_aprend () -> None:
            resp_new = entr_resp.get().strip()
            preg_new = entr_preg.get().strip()
            opc = selec_si_no.get()
            if not resp_new:
                messagebox.showwarning("Campo vacio", "Debes ingresar la respuesta correcta")
                entr_resp.focus_set()
                return
            if not preg_new:
                messagebox.showwarning("Campo vacio", "Debes ingresar un pregunta")
                entr_preg.focus_set()
                return
            if opc not in ("si", "no"):
                messagebox.showwarning("Seleccion requerida", "Debes indicar si la pregunta se contesta con un si o un no")
                return
            try:
                self.arbol.aprender(respuesta_corr=resp_new, new_preg=preg_new, resp_new_si=(opc == "si"))
            except (ValueError, RuntimeError) as exc:
                messagebox.showerror("Error al aprender", str(exc))
                return
            self._act_barra_estado()
            self._guard_auto()
            self.ini_part()
        ttk.Button(form, text="Guardar aprendizaje y jugar de nuevo", style="Accion.TButton", command=guard_aprend).pack(anchor=tk.W)
    def _guard_auto(self) -> None:
        if not self.gestor_arch.ruta_act:
            ruta = filedialog.asksaveasfilename(title="Selecciona un archivo JSON para guardar el arbol", defaultextension=".json", filetypes=[("JSON", "*.json")])
            if not ruta:
                messagebox.showwarning("Sin archivo de guardado", "El arbol crecio en memoria, pero no se selecciono un JSON para guardarlo")
                return
            self.gestor_arch.ruta_act = ruta
        try:
            ruta_guard = self.gestor_arch.guardar_arbol(self.arbol)
            self._act_barra_estado()
            messagebox.showinfo("Aprendizaje guardado", f"Arbol actualizado automaticamente en: \n{ruta_guard}")
        except ErrorArchivoArbol as err:
            messagebox.showerror("Error al guardar automaticamente", f"Se actualizo el arbol en memoria pero ocurrio un error: \n{err}")