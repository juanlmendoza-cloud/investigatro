import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import re
import urllib.request
import urllib.parse
import json

# --- CONFIGURACIÓN ESTÉTICA (PALETA BALATRO) ---
COLORES = {
    "TITULO": "#ef476f",       
    "ANTECEDENTES": "#118ab2",  
    "POTENCIADOR": "#ffd166",   
    "VACIA": "#2b2b2b",         
    "FONDO": "#073b4c",         
    "UI_DARK": "#062a36",       
    "TEXTO": "#ffffff",         
    "EXITO": "#06d6a0",         
    "PELIGRO": "#d00000"        
}

# --- DATOS DE LAS CARTAS ---
DATOS_CARTAS = {
    "TITULO": {
        "Título": "¿Cómo se llama tu obra maestra? (Define tu objeto de estudio)",
        "Objetivo": "¿Qué buscas lograr con esta investigación?",
        "Problema": "¿Qué conflicto o vacío de conocimiento quieres resolver?"
    },
    "ANTECEDENTES": {
        "Estado del arte": "¿Qué se ha investigado recientemente sobre esto?",
        "Marco Teórico": "¿Qué teoría científica fundamenta tu investigación?",
        "Marco Conceptual": "Define de forma académica tu concepto principal.",
        "Referencia": "¿En qué contexto (lugar/tiempo) ocurre tu estudio?"
    }
}

POTENCIADORES = {
    "Soborno": "Aprobación automática. El profesor no busca en internet.",
    "Café Cargado": "El profesor está de buen humor (0% probabilidad de rechazo injusto).",
    "Lupa Rota": "El profesor no leerá la longitud de tus respuestas.",
    "Reinicio": "Recuperas tus 2 intentos de descarte inmediatamente."
}

class Investigatro:
    def __init__(self, root):
        self.root = root
        self.root.title("INVESTIGATRO - Conciencia Ultra")
        self.root.geometry("1200x800")
        self.root.configure(bg=COLORES["FONDO"])
        
        self.tema_general = ""
        self.intentos_partida = 3
        self.descartes_restantes = 2
        self.inventario_pot = None
        self.pot_activo = None
        self.cartas_mesa = []
        self.indices_seleccionados = set()
        
        self.menu_inicio()

    def limpiar_pantalla(self):
        for w in self.root.winfo_children(): w.destroy()

    def menu_inicio(self):
        self.limpiar_pantalla()
        tk.Label(self.root, text="INVESTIGATRO", font=("Courier New", 70, "bold"), 
                 bg=COLORES["FONDO"], fg=COLORES["EXITO"]).pack(pady=60)
        tk.Label(self.root, text="v2.0 - Motor de Búsqueda Académico Activado", font=("Courier New", 14), 
                 bg=COLORES["FONDO"], fg="cyan").pack(pady=0)
        
        style = {"font": ("Courier New", 18, "bold"), "width": 25, "bg": COLORES["UI_DARK"], 
                 "fg": "white", "bd": 5, "relief": "raised", "activebackground": "#111"}
        
        tk.Button(self.root, text="INICIAR DEFENSA", command=self.pedir_tema, **style).pack(pady=20)
        tk.Button(self.root, text="INSTRUCCIONES", command=self.mostrar_instrucciones, **style).pack(pady=10)
        tk.Button(self.root, text="SALIR DEL JUEGO", command=self.root.quit, **style).pack(pady=10)

    def mostrar_instrucciones(self):
        inst = (
            "CÓMO APROBAR TU TESIS:\n"
            "------------------------------\n"
            "• Elige 1 carta Rosa y 1 Azul para responderlas.\n"
            "• DESCARTAR: Puedes cambiar hasta 3 cartas (2 usos).\n"
            "• POTENCIADORES: Al tomar uno, dejará un espacio vacío. Úsalo antes de presentar.\n"
            "• LA CONCIENCIA ULTRA: El profesor está conectado a Internet. Si escribes "
            "términos inventados o cosas sin sentido, el juego buscará en bases de datos reales (Wikipedia) "
            "para desmentirte. ¡Debes escribir conceptos que existan de verdad en la ciencia o historia!"
        )
        messagebox.showinfo("GUÍA DEL ESTUDIANTE", inst)

    def pedir_tema(self):
        self.tema_general = simpledialog.askstring("TEMA", "Define tu área de estudio:") or "Estudio del Vacío"
        self.intentos_partida = 3
        self.nueva_ronda()

    def nueva_ronda(self):
        self.descartes_restantes = 2
        self.indices_seleccionados.clear()
        self.generar_mazo_estricto()
        self.renderizar_mesa()

    def generar_mazo_estricto(self):
        tits = [{"tipo": "TITULO", "sub": k, "preg": v} for k, v in random.sample(list(DATOS_CARTAS["TITULO"].items()), 3)]
        ants = [{"tipo": "ANTECEDENTES", "sub": k, "preg": v} for k, v in random.sample(list(DATOS_CARTAS["ANTECEDENTES"].items()), 3)]
        p_key = random.choice(list(POTENCIADORES.keys()))
        pot = [{"tipo": "POTENCIADOR", "sub": p_key, "preg": POTENCIADORES[p_key]}]
        
        self.cartas_mesa = tits + ants + pot
        random.shuffle(self.cartas_mesa)

    def renderizar_mesa(self):
        self.limpiar_pantalla()
        
        header = tk.Frame(self.root, bg=COLORES["UI_DARK"], height=80)
        header.pack(fill="x", side="top")
        
        tk.Label(header, text=f"TEMA: {self.tema_general.upper()}", bg=COLORES["UI_DARK"], 
                 fg=COLORES["TEXTO"], font=("Courier New", 14, "bold")).pack(side="left", padx=20)
        tk.Label(header, text=f"DESCARTES: {self.descartes_restantes}", bg=COLORES["UI_DARK"], 
                 fg="cyan", font=("Courier New", 14, "bold")).pack(side="left", padx=50)

        inv_label = f"ITEM: {self.inventario_pot if self.inventario_pot else '--'}"
        tk.Label(header, text=inv_label, bg=COLORES["UI_DARK"], 
                 fg=COLORES["POTENCIADOR"], font=("Courier New", 14, "bold")).pack(side="right", padx=20)

        self.f_cartas = tk.Frame(self.root, bg=COLORES["FONDO"])
        self.f_cartas.pack(pady=40)
        
        self.botones_cartas = []
        for i, c in enumerate(self.cartas_mesa):
            txt = f"{c['tipo']}\n─\n{c['sub']}\n\n{c['preg']}"
            
            es_sel = i in self.indices_seleccionados
            bg_color = COLORES["EXITO"] if es_sel else COLORES[c['tipo']]
            borde = 10 if es_sel else 2
            relieve = "sunken" if es_sel else "raised"

            btn = tk.Button(self.f_cartas, text=txt, font=("Courier New", 9, "bold"), 
                           width=18, height=15, bg=bg_color, fg="black" if c["tipo"] != "VACIA" else "gray", 
                           wraplength=120, relief=relieve, bd=borde, command=lambda idx=i: self.click_carta(idx))
            btn.grid(row=0, column=i, padx=10)
            self.botones_cartas.append(btn)

        footer = tk.Frame(self.root, bg=COLORES["FONDO"])
        footer.pack(pady=20)

        self.btn_desc = tk.Button(footer, text="DESCARTAR (Máx 3)", font=("Courier New", 14, "bold"),
                                 command=self.accion_descarte, bg=COLORES["PELIGRO"], fg="white", 
                                 width=18, state="normal" if self.descartes_restantes > 0 else "disabled")
        self.btn_desc.pack(side="left", padx=15)

        self.btn_p_use = tk.Button(footer, text="USAR ITEM", font=("Courier New", 14, "bold"),
                                  command=self.activar_pot, bg="#444", fg="white", 
                                  width=15, state="normal" if self.inventario_pot else "disabled")
        if self.inventario_pot: self.btn_p_use.config(bg=COLORES["POTENCIADOR"], fg="black")
        self.btn_p_use.pack(side="left", padx=15)

        self.btn_go = tk.Button(footer, text="PRESENTAR TESIS", font=("Courier New", 16, "bold"),
                               command=self.sustentar, bg=COLORES["EXITO"], fg="black", width=20)
        self.btn_go.pack(side="left", padx=15)

    def click_carta(self, idx):
        c = self.cartas_mesa[idx]
        
        if c["tipo"] == "VACIA": return 

        if c["tipo"] == "POTENCIADOR":
            if self.inventario_pot:
                messagebox.showwarning("INVENTARIO", "Ya tienes un potenciador guardado.")
            else:
                self.inventario_pot = c["sub"]
                self.cartas_mesa[idx] = {"tipo": "VACIA", "sub": "Agotado", "preg": "El objeto fue tomado de la mesa."}
                messagebox.showinfo("OBJETO", f"¡Guardaste: {self.inventario_pot}!")
                self.renderizar_mesa()
            return

        if idx in self.indices_seleccionados:
            self.indices_seleccionados.remove(idx)
        else:
            self.indices_seleccionados.add(idx)
        self.renderizar_mesa()

    def accion_descarte(self):
        sel = [i for i in self.indices_seleccionados if self.cartas_mesa[i]["tipo"] not in ["POTENCIADOR", "VACIA"]]
        if not sel or len(sel) > 3:
            messagebox.showwarning("DESCARTES", "Selecciona entre 1 y 3 cartas para descartar.")
            return

        for idx in sel:
            tipo = self.cartas_mesa[idx]["tipo"]
            pool = DATOS_CARTAS[tipo]
            k, v = random.choice(list(pool.items()))
            self.cartas_mesa[idx] = {"tipo": tipo, "sub": k, "preg": v}
        
        self.descartes_restantes -= 1
        self.indices_seleccionados.clear()
        self.renderizar_mesa()

    def activar_pot(self):
        self.pot_activo = self.inventario_pot
        if self.pot_activo == "Reinicio":
            self.descartes_restantes = 2
            self.inventario_pot = None
            messagebox.showinfo("BOOST", "¡Tus descartes fueron restaurados!")
            self.pot_activo = None
        else:
            self.inventario_pot = None
            messagebox.showinfo("BOOST", f"¡Has activado: {self.pot_activo}!")
        self.renderizar_mesa()

    # --- MOTOR DE BÚSQUEDA EN INTERNET ---
    def buscar_en_internet(self, texto):
        """Consulta la API de Wikipedia para verificar si los conceptos del jugador existen."""
        # Extraer palabras de más de 3 letras
        palabras = [p for p in re.findall(r'\w+', texto.lower()) if len(p) > 3]
        if len(palabras) < 2: return False # Textos muy cortos o absurdos fallan automáticamente
        
        # Unir las 4 palabras más importantes para la búsqueda
        query = " ".join(palabras[:4])
        url = f"https://es.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(query)}&utf8=&format=json"
        
        try:
            # Petición a Internet real
            req = urllib.request.Request(url, headers={'User-Agent': 'InvestigatroGame/1.0'})
            respuesta = urllib.request.urlopen(req, timeout=3)
            datos = json.loads(respuesta.read())
            resultados = datos.get('query', {}).get('search', [])
            
            # Si Wikipedia arroja al menos 1 artículo relacionado, el concepto es real/coherente
            return len(resultados) > 0 
        except Exception:
            # Si no hay internet o falla la conexión, perdonamos al jugador para no romper el juego
            return True

    def sustentar(self):
        sel_cartas = [self.cartas_mesa[i] for i in self.indices_seleccionados]
        tits = [c for c in sel_cartas if c["tipo"] == "TITULO"]
        ants = [c for c in sel_cartas if c["tipo"] == "ANTECEDENTES"]

        if len(tits) != 1 or len(ants) != 1:
            messagebox.showerror("ERROR", "Debes seleccionar EXACTAMENTE 1 carta Rosa y 1 Azul.")
            return

        respuestas = {}
        for c in [tits[0], ants[0]]:
            r = simpledialog.askstring("DEFENSA", f"DEFENSA DE {c['sub'].upper()}:\n{c['preg']}")
            respuestas[c['sub']] = (r or "").strip()

        # Ventana de espera para simular tensión mientras busca en internet
        espera = tk.Toplevel(self.root)
        espera.title("Verificando...")
        espera.geometry("400x100")
        espera.configure(bg=COLORES["UI_DARK"])
        tk.Label(espera, text="El profesor está buscando en bases de datos de Internet...", 
                 fg="cyan", bg=COLORES["UI_DARK"], font=("Courier New", 10, "bold")).pack(pady=30)
        self.root.update()

        valido = True
        error = ""

        for titulo, respuesta in respuestas.items():
            palabras = respuesta.split()
            
            # 1. Rúbrica de Desarrollo (Longitud)
            if len(palabras) < 8 and self.pot_activo not in ["Lupa Rota", "Soborno"]:
                valido = False
                error = f"Profesor: 'Tu respuesta en {titulo} es inaceptable. ¡Falta desarrollo, no es ni un párrafo!'"
                break
                
            # 2. Rúbrica de Esfuerzo (Redacción)
            if len(palabras) > 0:
                promedio = sum(len(p) for p in palabras) / len(palabras)
                if promedio < 3.5 and self.pot_activo != "Soborno":
                    valido = False
                    error = f"Profesor: 'La redacción en {titulo} carece de sentido. ¡Usa vocabulario académico real!'"
                    break

        # 3. CONCIENCIA ULTRA (Verificación web en tiempo real)
        if valido and self.pot_activo != "Soborno":
            for titulo, respuesta in respuestas.items():
                if not self.buscar_en_internet(respuesta):
                    valido = False
                    error = f"Profesor: '¡MENTIROSO! Acabo de buscar tus conceptos de {titulo} en la base de datos de internet y no existe literatura que respalde lo que dices. ¡Inventaste todo!'"
                    break

        # 4. El Humor del Jurado (RNG de la vida real)
        if valido and self.pot_activo not in ["Café Cargado", "Soborno"]:
            if random.random() < 0.20: 
                valido = False
                excusas = [
                    "'Tus fuentes de internet no están citadas en formato APA 7ma edición.'",
                    "'No me convence el enfoque epistemológico que estás usando.'",
                    "'El marco temporal de tu referencia es muy ambiguo. Rechazado.'"
                ]
                error = f"El profesor suspira profundamente y dice:\n{random.choice(excusas)}"

        espera.destroy() # Cerrar ventana de carga

        if valido:
            messagebox.showinfo("¡VICTORIA!", "Profesor: 'He verificado tus datos en internet... Sorprendentemente, todo tiene base científica.'\n\n¡TESIS APROBADA!")
            self.menu_inicio()
        else:
            self.intentos_partida -= 1
            if self.intentos_partida > 0:
                messagebox.showwarning("RECHAZADO", f"{error}\n\nTe quedan {self.intentos_partida} intentos.")
                self.nueva_ronda()
            else:
                messagebox.showerror("GAME OVER", f"{error}\n\n¡ESTÁS EXPULSADO DE LA ACADEMIA!")
                self.menu_inicio()
        
        self.pot_activo = None

if __name__ == "__main__":
    root = tk.Tk()
    app = Investigatro(root)
    root.mainloop()