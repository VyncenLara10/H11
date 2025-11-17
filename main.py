import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from tkinter import font as tkfont
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import uuid


# CONFIGURACIÓN DE BASE DE DATOS

class DatabaseManager:
    def __init__(self):
        self.client = MongoClient('mongodb://localhost:27017/')
        self.db = self.client['proyecto_beneficiarios']
        self.encargados = self.db['encargados']
        self.proyectos = self.db['proyectos']
    
    def close(self):
        self.client.close()

# VENTANA PRINCIPAL
class SistemaGestionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Proyectos - MongoDB")
        self.root.geometry("1200x700")
        self.root.configure(bg="#f0f0f0")
        
        self.configurar_estilos()
        self.db = DatabaseManager()
        self.crear_interfaz()
        self.actualizar_lista_encargados()
        self.actualizar_lista_proyectos()
    
    def configurar_estilos(self):
        self.font_title = tkfont.Font(family="Segoe UI", size=16, weight="bold")
        self.font_subtitle = tkfont.Font(family="Segoe UI", size=12, weight="bold")
        self.font_normal = tkfont.Font(family="Segoe UI", size=10)
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TNotebook', background='#f0f0f0')
        style.configure('TNotebook.Tab', padding=[20, 10], font=('Segoe UI', 10))
        style.map('TNotebook.Tab', background=[('selected', '#2563eb')], 
                  foreground=[('selected', 'white')])
        
        style.configure('Primary.TButton', font=('Segoe UI', 10), padding=10)
        style.map('Primary.TButton', background=[('active', '#1e40af')])
        
    def crear_interfaz(self):
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title_label = tk.Label(main_frame, text="Sistema de Gestión de Proyectos",
                              font=self.font_title, bg="#f0f0f0", fg="#2563eb")
        title_label.pack(pady=(0, 20))
        
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        self.crear_tab_encargados()
        self.crear_tab_proyectos()
    
    # TAB: ENCARGADOS
    
    def crear_tab_encargados(self):
        tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(tab, text="Encargados")
        
        # Frame izquierdo (Lista)
        left_frame = tk.Frame(tab, bg="white")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Título y botones
        header_frame = tk.Frame(left_frame, bg="white")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header_frame, text="Lista de Encargados", font=self.font_subtitle,
                bg="white").pack(side=tk.LEFT)
        
        btn_frame = tk.Frame(header_frame, bg="white")
        btn_frame.pack(side=tk.RIGHT)
        
        tk.Button(btn_frame, text="Nuevo", command=self.nuevo_encargado,
                 bg="#10b981", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Actualizar", command=self.actualizar_lista_encargados,
                 bg="#3b82f6", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT)
        
        # Búsqueda
        search_frame = tk.Frame(left_frame, bg="white")
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, text="Buscar:", bg="white", 
                font=self.font_normal).pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_encargado_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_encargado_var,
                               font=self.font_normal, width=30)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        search_entry.bind('<KeyRelease>', lambda e: self.buscar_encargados())
        
        # Treeview
        tree_frame = tk.Frame(left_frame, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree_encargados = ttk.Treeview(tree_frame, columns=('Nombre', 'Dirección', 'DPI'),
                                           show='headings', yscrollcommand=scrollbar.set)
        
        self.tree_encargados.heading('Nombre', text='Nombre')
        self.tree_encargados.heading('Dirección', text='Dirección')
        self.tree_encargados.heading('DPI', text='DPI')
        
        self.tree_encargados.column('Nombre', width=200)
        self.tree_encargados.column('Dirección', width=250)
        self.tree_encargados.column('DPI', width=120)
        
        self.tree_encargados.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree_encargados.yview)
        
        # Botones de acción
        action_frame = tk.Frame(left_frame, bg="white")
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(action_frame, text="Editar", command=self.editar_encargado,
                 bg="#f59e0b", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="Eliminar", command=self.eliminar_encargado,
                 bg="#ef4444", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT)
        
        tk.Button(action_frame, text="Ver Detalles", command=self.ver_detalle_encargado,
                 bg="#8b5cf6", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        # Frame derecho (Detalles)
        self.right_frame_encargados = tk.Frame(tab, bg="#f9fafb", relief=tk.RIDGE, bd=2)
        self.right_frame_encargados.pack(side=tk.RIGHT, fill=tk.BOTH, padx=10, pady=10, ipadx=20, ipady=20)
        
        tk.Label(self.right_frame_encargados, text="Detalles del Encargado",
                font=self.font_subtitle, bg="#f9fafb").pack(pady=10)
        
        self.detalle_encargado_text = scrolledtext.ScrolledText(
            self.right_frame_encargados, width=40, height=30, font=self.font_normal,
            wrap=tk.WORD, bg="white", relief=tk.FLAT)
        self.detalle_encargado_text.pack(fill=tk.BOTH, expand=True)
    
    # TAB: PROYECTOS
    
    def crear_tab_proyectos(self):
        tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(tab, text="Proyectos")
        
        # Frame izquierdo (Lista)
        left_frame = tk.Frame(tab, bg="white")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Título y botones
        header_frame = tk.Frame(left_frame, bg="white")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header_frame, text="Lista de Proyectos", font=self.font_subtitle,
                bg="white").pack(side=tk.LEFT)
        
        btn_frame = tk.Frame(header_frame, bg="white")
        btn_frame.pack(side=tk.RIGHT)
        
        tk.Button(btn_frame, text="Nuevo", command=self.nuevo_proyecto,
                 bg="#10b981", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Actualizar", command=self.actualizar_lista_proyectos,
                 bg="#3b82f6", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT)
        
        # Búsqueda
        search_frame = tk.Frame(left_frame, bg="white")
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, text="Buscar:", bg="white",
                font=self.font_normal).pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_proyecto_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_proyecto_var,
                               font=self.font_normal, width=30)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        search_entry.bind('<KeyRelease>', lambda e: self.buscar_proyectos())
        
        # Treeview
        tree_frame = tk.Frame(left_frame, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree_proyectos = ttk.Treeview(tree_frame, 
                                          columns=('Nombre', 'Encargado', 'Presupuesto', 'Estado', 'Familias'),
                                          show='headings', yscrollcommand=scrollbar.set)
        
        self.tree_proyectos.heading('Nombre', text='Nombre Proyecto')
        self.tree_proyectos.heading('Encargado', text='Encargado')
        self.tree_proyectos.heading('Presupuesto', text='Presupuesto')
        self.tree_proyectos.heading('Estado', text='Estado')
        self.tree_proyectos.heading('Familias', text='# Familias')
        
        self.tree_proyectos.column('Nombre', width=200)
        self.tree_proyectos.column('Encargado', width=150)
        self.tree_proyectos.column('Presupuesto', width=120)
        self.tree_proyectos.column('Estado', width=100)
        self.tree_proyectos.column('Familias', width=80)
        
        self.tree_proyectos.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree_proyectos.yview)
        
        # Botones de acción
        action_frame = tk.Frame(left_frame, bg="white")
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(action_frame, text="Editar", command=self.editar_proyecto,
                 bg="#f59e0b", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="Eliminar", command=self.eliminar_proyecto,
                 bg="#ef4444", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT)
        
        tk.Button(action_frame, text="Ver Detalles", command=self.ver_detalle_proyecto,
                 bg="#8b5cf6", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="Gestionar Familias", command=self.gestionar_familias,
                 bg="#ec4899", fg="white", font=self.font_normal, padx=15, pady=5,
                 cursor="hand2").pack(side=tk.LEFT)
        
        # Frame derecho (Detalles)
        self.right_frame_proyectos = tk.Frame(tab, bg="#f9fafb", relief=tk.RIDGE, bd=2)
        self.right_frame_proyectos.pack(side=tk.RIGHT, fill=tk.BOTH, padx=10, pady=10, ipadx=20, ipady=20)
        
        tk.Label(self.right_frame_proyectos, text="Detalles del Proyecto",
                font=self.font_subtitle, bg="#f9fafb").pack(pady=10)
        
        self.detalle_proyecto_text = scrolledtext.ScrolledText(
            self.right_frame_proyectos, width=40, height=30, font=self.font_normal,
            wrap=tk.WORD, bg="white", relief=tk.FLAT)
        self.detalle_proyecto_text.pack(fill=tk.BOTH, expand=True)
    
    # FUNCIONES DE ENCARGADOS
    
    def actualizar_lista_encargados(self):
        # Limpiar árbol
        for item in self.tree_encargados.get_children():
            self.tree_encargados.delete(item)
        
        # Obtener encargados
        encargados = list(self.db.encargados.find())
        
        for enc in encargados:
            self.tree_encargados.insert('', 'end', values=(
                enc.get('nombre', ''),
                enc.get('direccion', ''),
                enc.get('dpi', '')
            ), tags=(str(enc['_id']),))
    
    def buscar_encargados(self):
        query = self.search_encargado_var.get().strip()
        
        # Limpiar árbol
        for item in self.tree_encargados.get_children():
            self.tree_encargados.delete(item)
        
        if query:
            # Buscar por nombre o DPI
            encargados = list(self.db.encargados.find({
                '$or': [
                    {'nombre': {'$regex': query, '$options': 'i'}},
                    {'dpi': {'$regex': query, '$options': 'i'}}
                ]
            }))
        else:
            encargados = list(self.db.encargados.find())
        
        for enc in encargados:
            self.tree_encargados.insert('', 'end', values=(
                enc.get('nombre', ''),
                enc.get('direccion', ''),
                enc.get('dpi', '')
            ), tags=(str(enc['_id']),))
    
    def nuevo_encargado(self):
        FormularioEncargado(self.root, self.db, callback=self.actualizar_lista_encargados)
    
    def editar_encargado(self):
        selected = self.tree_encargados.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un encargado para editar")
            return
        
        item = self.tree_encargados.item(selected[0])
        enc_id = item['tags'][0]
        
        encargado = self.db.encargados.find_one({'_id': ObjectId(enc_id)})
        if encargado:
            FormularioEncargado(self.root, self.db, encargado=encargado, 
                              callback=self.actualizar_lista_encargados)
    
    def eliminar_encargado(self):
        selected = self.tree_encargados.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un encargado para eliminar")
            return
        
        if messagebox.askyesno("Confirmar", "¿Estás seguro de eliminar este encargado?"):
            item = self.tree_encargados.item(selected[0])
            enc_id = item['tags'][0]
            
            # Verificar que no tenga proyectos asignados
            proyectos = self.db.proyectos.count_documents({'encargado_id': enc_id})
            if proyectos > 0:
                messagebox.showerror("Error", 
                                    f"No se puede eliminar. Este encargado tiene {proyectos} proyecto(s) asignado(s)")
                return
            
            self.db.encargados.delete_one({'_id': ObjectId(enc_id)})
            self.actualizar_lista_encargados()
            messagebox.showinfo("Éxito", "Encargado eliminado correctamente")
    
    def ver_detalle_encargado(self):
        selected = self.tree_encargados.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un encargado para ver detalles")
            return
        
        item = self.tree_encargados.item(selected[0])
        enc_id = item['tags'][0]
        
        encargado = self.db.encargados.find_one({'_id': ObjectId(enc_id)})
        if encargado:
            # Contar proyectos
            num_proyectos = self.db.proyectos.count_documents({'encargado_id': enc_id})
            
            detalles = f"""
================================================
     DETALLES DEL ENCARGADO
================================================

INFORMACIÓN PERSONAL

Nombre:
  {encargado.get('nombre', 'N/A')}

Dirección:
  {encargado.get('direccion', 'N/A')}

DPI:
  {encargado.get('dpi', 'N/A')}

------------------------------------------------

PROYECTOS ASIGNADOS

Total de proyectos: {num_proyectos}
"""
            
            # Listar proyectos
            proyectos = list(self.db.proyectos.find({'encargado_id': enc_id}))
            if proyectos:
                detalles += "\nProyectos:\n"
                for i, p in enumerate(proyectos, 1):
                    estado = "Finalizado" if p.get('finalizado') else "En Proceso"
                    num_familias = len(p.get('familias', []))
                    detalles += f"\n{i}. {p.get('nombre')}\n"
                    detalles += f"   Estado: {estado}\n"
                    detalles += f"   Presupuesto: Q{p.get('presupuesto', 0):,.2f}\n"
                    detalles += f"   Familias beneficiadas: {num_familias}\n"
            
            self.detalle_encargado_text.delete('1.0', tk.END)
            self.detalle_encargado_text.insert('1.0', detalles)
    
    # FUNCIONES DE PROYECTOS
    
    def actualizar_lista_proyectos(self):
        # Limpiar árbol
        for item in self.tree_proyectos.get_children():
            self.tree_proyectos.delete(item)
        
        # Obtener proyectos
        proyectos = list(self.db.proyectos.find())
        
        for proy in proyectos:
            # Obtener nombre del encargado
            encargado_nombre = "Sin asignar"
            if 'encargado_id' in proy:
                enc = self.db.encargados.find_one({'_id': ObjectId(proy['encargado_id'])})
                if enc:
                    encargado_nombre = enc.get('nombre', 'Sin asignar')
            
            estado = "Finalizado" if proy.get('finalizado') else "En Proceso"
            num_familias = len(proy.get('familias', []))
            
            self.tree_proyectos.insert('', 'end', values=(
                proy.get('nombre', ''),
                encargado_nombre,
                f"Q{proy.get('presupuesto', 0):,.2f}",
                estado,
                num_familias
            ), tags=(str(proy['_id']),))
    
    def buscar_proyectos(self):
        query = self.search_proyecto_var.get().strip()
        
        # Limpiar árbol
        for item in self.tree_proyectos.get_children():
            self.tree_proyectos.delete(item)
        
        if query:
            proyectos = list(self.db.proyectos.find({
                'nombre': {'$regex': query, '$options': 'i'}
            }))
        else:
            proyectos = list(self.db.proyectos.find())
        
        for proy in proyectos:
            encargado_nombre = "Sin asignar"
            if 'encargado_id' in proy:
                enc = self.db.encargados.find_one({'_id': ObjectId(proy['encargado_id'])})
                if enc:
                    encargado_nombre = enc.get('nombre', 'Sin asignar')
            
            estado = "Finalizado" if proy.get('finalizado') else "En Proceso"
            num_familias = len(proy.get('familias', []))
            
            self.tree_proyectos.insert('', 'end', values=(
                proy.get('nombre', ''),
                encargado_nombre,
                f"Q{proy.get('presupuesto', 0):,.2f}",
                estado,
                num_familias
            ), tags=(str(proy['_id']),))
    
    def nuevo_proyecto(self):
        FormularioProyecto(self.root, self.db, callback=self.actualizar_lista_proyectos)
    
    def editar_proyecto(self):
        selected = self.tree_proyectos.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un proyecto para editar")
            return
        
        item = self.tree_proyectos.item(selected[0])
        proy_id = item['tags'][0]
        
        proyecto = self.db.proyectos.find_one({'_id': ObjectId(proy_id)})
        if proyecto:
            FormularioProyecto(self.root, self.db, proyecto=proyecto,
                             callback=self.actualizar_lista_proyectos)
    
    def eliminar_proyecto(self):
        selected = self.tree_proyectos.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un proyecto para eliminar")
            return
        
        if messagebox.askyesno("Confirmar", "¿Estás seguro de eliminar este proyecto?"):
            item = self.tree_proyectos.item(selected[0])
            proy_id = item['tags'][0]
            
            self.db.proyectos.delete_one({'_id': ObjectId(proy_id)})
            self.actualizar_lista_proyectos()
            messagebox.showinfo("Éxito", "Proyecto eliminado correctamente")
    
    def ver_detalle_proyecto(self):
        selected = self.tree_proyectos.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un proyecto para ver detalles")
            return
        
        item = self.tree_proyectos.item(selected[0])
        proy_id = item['tags'][0]
        
        proyecto = self.db.proyectos.find_one({'_id': ObjectId(proy_id)})
        if proyecto:
            # Obtener encargado
            encargado_nombre = "Sin asignar"
            if 'encargado_id' in proyecto:
                enc = self.db.encargados.find_one({'_id': ObjectId(proyecto['encargado_id'])})
                if enc:
                    encargado_nombre = enc.get('nombre', 'Sin asignar')
            
            estado = "Finalizado" if proyecto.get('finalizado') else "En Proceso"
            familias = proyecto.get('familias', [])
            
            detalles = f"""
================================================
      DETALLES DEL PROYECTO
================================================

INFORMACIÓN GENERAL

Nombre:
  {proyecto.get('nombre', 'N/A')}

Encargado:
  {encargado_nombre}

Estado:
  {estado}

------------------------------------------------

FECHAS

Fecha Inicio:
  {proyecto.get('fechaInicio', 'N/A')}

Fecha Fin:
  {proyecto.get('fechaFin', 'N/A')}

------------------------------------------------

PRESUPUESTO

Total:
  Q{proyecto.get('presupuesto', 0):,.2f}

------------------------------------------------

FAMILIAS BENEFICIADAS

Total de familias: {len(familias)}
"""
            
            if familias:
                total_ingresos = sum(f.get('ingresoMensual', 0) for f in familias)
                promedio_ingresos = total_ingresos / len(familias) if familias else 0
                
                detalles += f"\nIngreso total mensual: Q{total_ingresos:,.2f}\n"
                detalles += f"Ingreso promedio: Q{promedio_ingresos:,.2f}\n\n"
                detalles += "Listado de familias:\n"
                
                for i, fam in enumerate(familias, 1):
                    detalles += f"\n{i}. Dirección: {fam.get('direccion', 'N/A')}\n"
                    detalles += f"   Ingreso Mensual: Q{fam.get('ingresoMensual', 0):,.2f}\n"
            
            self.detalle_proyecto_text.delete('1.0', tk.END)
            self.detalle_proyecto_text.insert('1.0', detalles)
    
    def gestionar_familias(self):
        selected = self.tree_proyectos.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un proyecto para gestionar familias")
            return
        
        item = self.tree_proyectos.item(selected[0])
        proy_id = item['tags'][0]
        
        proyecto = self.db.proyectos.find_one({'_id': ObjectId(proy_id)})
        if proyecto:
            GestorFamilias(self.root, self.db, proyecto, 
                          callback=self.actualizar_lista_proyectos)
    
    def cerrar_aplicacion(self):
        if messagebox.askokcancel("Salir", "¿Deseas cerrar la aplicación?"):
            self.db.close()
            self.root.destroy()

# FORMULARIO DE ENCARGADOS

class FormularioEncargado:
    def __init__(self, parent, db, encargado=None, callback=None):
        self.db = db
        self.encargado = encargado
        self.callback = callback
        
        # Crear ventana
        self.window = tk.Toplevel(parent)
        self.window.title("Nuevo Encargado" if not encargado else "Editar Encargado")
        self.window.geometry("500x400")
        self.window.resizable(False, False)
        self.window.configure(bg="white")
        
        # Centrar ventana
        self.window.transient(parent)
        self.window.grab_set()
        
        self.crear_formulario()
    
    def crear_formulario(self):
        # Frame principal
        main_frame = tk.Frame(self.window, bg="white", padx=30, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        titulo = "Nuevo Encargado" if not self.encargado else "Editar Encargado"
        tk.Label(main_frame, text=titulo, font=("Segoe UI", 14, "bold"),
                bg="white", fg="#2563eb").pack(pady=(0, 20))
        
        # Nombre
        tk.Label(main_frame, text="Nombre Completo *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.nombre_entry = tk.Entry(main_frame, font=("Segoe UI", 10))
        self.nombre_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Dirección
        tk.Label(main_frame, text="Dirección *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.direccion_entry = tk.Entry(main_frame, font=("Segoe UI", 10))
        self.direccion_entry.pack(fill=tk.X, pady=(0, 15))
        
        # DPI
        tk.Label(main_frame, text="DPI (13 dígitos) *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.dpi_entry = tk.Entry(main_frame, font=("Segoe UI", 10))
        self.dpi_entry.pack(fill=tk.X, pady=(0, 5))
        
        tk.Label(main_frame, text="Ingresa los 13 dígitos del DPI sin espacios",
                font=("Segoe UI", 8), bg="white", fg="#6b7280",
                anchor="w").pack(fill=tk.X, pady=(0, 20))
        
        # Cargar datos si es edición
        if self.encargado:
            self.nombre_entry.insert(0, self.encargado.get('nombre', ''))
            self.direccion_entry.insert(0, self.encargado.get('direccion', ''))
            self.dpi_entry.insert(0, self.encargado.get('dpi', ''))
        
        # Botones
        btn_frame = tk.Frame(main_frame, bg="white")
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(btn_frame, text="Guardar", command=self.guardar,
                 bg="#10b981", fg="white", font=("Segoe UI", 10),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, expand=True, padx=5)
        
        tk.Button(btn_frame, text="Cancelar", command=self.window.destroy,
                 bg="#6b7280", fg="white", font=("Segoe UI", 10),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, expand=True, padx=5)
    
    def guardar(self):
        # Validar campos
        nombre = self.nombre_entry.get().strip()
        direccion = self.direccion_entry.get().strip()
        dpi = self.dpi_entry.get().strip()
        
        if not nombre or not direccion or not dpi:
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        
        if len(dpi) != 13 or not dpi.isdigit():
            messagebox.showerror("Error", "El DPI debe tener exactamente 13 dígitos")
            return
        
        # Crear/actualizar documento
        documento = {
            'nombre': nombre,
            'direccion': direccion,
            'dpi': dpi
        }
        
        if self.encargado:
            # Actualizar
            self.db.encargados.update_one(
                {'_id': self.encargado['_id']},
                {'$set': documento}
            )
            messagebox.showinfo("Éxito", "Encargado actualizado correctamente")
        else:
            # Verificar DPI único
            if self.db.encargados.find_one({'dpi': dpi}):
                messagebox.showerror("Error", "Ya existe un encargado con este DPI")
                return
            
            # Crear
            self.db.encargados.insert_one(documento)
            messagebox.showinfo("Éxito", "Encargado creado correctamente")
        
        if self.callback:
            self.callback()
        
        self.window.destroy()

# FORMULARIO DE PROYECTOS

class FormularioProyecto:
    def __init__(self, parent, db, proyecto=None, callback=None):
        self.db = db
        self.proyecto = proyecto
        self.callback = callback
        
        # Crear ventana
        self.window = tk.Toplevel(parent)
        self.window.title("Nuevo Proyecto" if not proyecto else "Editar Proyecto")
        self.window.geometry("550x550")
        self.window.resizable(False, False)
        self.window.configure(bg="white")
        
        # Centrar ventana
        self.window.transient(parent)
        self.window.grab_set()
        
        self.crear_formulario()
    
    def crear_formulario(self):
        # Frame principal
        main_frame = tk.Frame(self.window, bg="white", padx=30, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        titulo = "Nuevo Proyecto" if not self.proyecto else "Editar Proyecto"
        tk.Label(main_frame, text=titulo, font=("Segoe UI", 14, "bold"),
                bg="white", fg="#2563eb").pack(pady=(0, 20))
        
        # Nombre
        tk.Label(main_frame, text="Nombre del Proyecto *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.nombre_entry = tk.Entry(main_frame, font=("Segoe UI", 10))
        self.nombre_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Fechas
        fecha_frame = tk.Frame(main_frame, bg="white")
        fecha_frame.pack(fill=tk.X, pady=(0, 15))
        
        left = tk.Frame(fecha_frame, bg="white")
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(left, text="Fecha Inicio *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.fecha_inicio_entry = tk.Entry(left, font=("Segoe UI", 10))
        self.fecha_inicio_entry.pack(fill=tk.X)
        tk.Label(left, text="Formato: YYYY-MM-DD", font=("Segoe UI", 8),
                bg="white", fg="#6b7280").pack(fill=tk.X)
        
        right = tk.Frame(fecha_frame, bg="white")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right, text="Fecha Fin *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.fecha_fin_entry = tk.Entry(right, font=("Segoe UI", 10))
        self.fecha_fin_entry.pack(fill=tk.X)
        tk.Label(right, text="Formato: YYYY-MM-DD", font=("Segoe UI", 8),
                bg="white", fg="#6b7280").pack(fill=tk.X)
        
        # Presupuesto
        tk.Label(main_frame, text="Presupuesto (Q) *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.presupuesto_entry = tk.Entry(main_frame, font=("Segoe UI", 10))
        self.presupuesto_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Encargado
        tk.Label(main_frame, text="Encargado *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        
        self.encargado_var = tk.StringVar()
        self.encargado_combo = ttk.Combobox(main_frame, textvariable=self.encargado_var,
                                           font=("Segoe UI", 10), state="readonly")
        
        # Cargar encargados
        encargados = list(self.db.encargados.find())
        self.encargados_dict = {f"{e['nombre']} (DPI: {e['dpi']})": str(e['_id']) 
                               for e in encargados}
        self.encargado_combo['values'] = list(self.encargados_dict.keys())
        self.encargado_combo.pack(fill=tk.X, pady=(0, 15))
        
        # Finalizado
        self.finalizado_var = tk.BooleanVar()
        tk.Checkbutton(main_frame, text="Proyecto Finalizado",
                      variable=self.finalizado_var, font=("Segoe UI", 10),
                      bg="white", cursor="hand2").pack(anchor="w", pady=(0, 20))
        
        # Cargar datos si es edición
        if self.proyecto:
            self.nombre_entry.insert(0, self.proyecto.get('nombre', ''))
            self.fecha_inicio_entry.insert(0, self.proyecto.get('fechaInicio', ''))
            self.fecha_fin_entry.insert(0, self.proyecto.get('fechaFin', ''))
            self.presupuesto_entry.insert(0, str(self.proyecto.get('presupuesto', '')))
            self.finalizado_var.set(self.proyecto.get('finalizado', False))
            
            if 'encargado_id' in self.proyecto:
                enc = self.db.encargados.find_one({'_id': ObjectId(self.proyecto['encargado_id'])})
                if enc:
                    key = f"{enc['nombre']} (DPI: {enc['dpi']})"
                    if key in self.encargados_dict:
                        self.encargado_combo.set(key)
        
        # Botones
        btn_frame = tk.Frame(main_frame, bg="white")
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(btn_frame, text="Guardar", command=self.guardar,
                 bg="#10b981", fg="white", font=("Segoe UI", 10),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, expand=True, padx=5)
        
        tk.Button(btn_frame, text="Cancelar", command=self.window.destroy,
                 bg="#6b7280", fg="white", font=("Segoe UI", 10),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, expand=True, padx=5)
    
    def guardar(self):
        # Validar campos
        nombre = self.nombre_entry.get().strip()
        fecha_inicio = self.fecha_inicio_entry.get().strip()
        fecha_fin = self.fecha_fin_entry.get().strip()
        presupuesto_str = self.presupuesto_entry.get().strip()
        encargado_key = self.encargado_combo.get()
        
        if not all([nombre, fecha_inicio, fecha_fin, presupuesto_str, encargado_key]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        
        try:
            presupuesto = float(presupuesto_str)
            if presupuesto <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "El presupuesto debe ser un número positivo")
            return
        
        # Validar fechas
        try:
            datetime.strptime(fecha_inicio, '%Y-%m-%d')
            datetime.strptime(fecha_fin, '%Y-%m-%d')
            if fecha_fin < fecha_inicio:
                messagebox.showerror("Error", "La fecha fin debe ser posterior a la fecha inicio")
                return
        except ValueError:
            messagebox.showerror("Error", "Las fechas deben estar en formato YYYY-MM-DD")
            return
        
        # Obtener ID del encargado
        encargado_id = self.encargados_dict[encargado_key]
        
        # Crear/actualizar documento
        documento = {
            'nombre': nombre,
            'fechaInicio': fecha_inicio,
            'fechaFin': fecha_fin,
            'presupuesto': presupuesto,
            'finalizado': self.finalizado_var.get(),
            'encargado_id': encargado_id
        }
        
        if self.proyecto:
            # Actualizar (mantener familias)
            self.db.proyectos.update_one(
                {'_id': self.proyecto['_id']},
                {'$set': documento}
            )
            messagebox.showinfo("Éxito", "Proyecto actualizado correctamente")
        else:
            # Crear nuevo (inicializar array de familias vacío)
            documento['familias'] = []
            self.db.proyectos.insert_one(documento)
            messagebox.showinfo("Éxito", "Proyecto creado correctamente")
        
        if self.callback:
            self.callback()
        
        self.window.destroy()

# GESTOR DE FAMILIAS

class GestorFamilias:
    def __init__(self, parent, db, proyecto, callback=None):
        self.db = db
        self.proyecto = proyecto
        self.callback = callback
        
        # Crear ventana
        self.window = tk.Toplevel(parent)
        self.window.title(f"Gestionar Familias - {proyecto.get('nombre', '')}")
        self.window.geometry("800x600")
        self.window.configure(bg="white")
        
        # Centrar ventana
        self.window.transient(parent)
        self.window.grab_set()
        
        self.crear_interfaz()
    
    def crear_interfaz(self):
        # Frame principal
        main_frame = tk.Frame(self.window, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        tk.Label(main_frame, text="Gestión de Familias Beneficiadas",
                font=("Segoe UI", 14, "bold"), bg="white", fg="#2563eb").pack(pady=(0, 10))
        
        tk.Label(main_frame, text=f"Proyecto: {self.proyecto.get('nombre', '')}",
                font=("Segoe UI", 10), bg="white", fg="#6b7280").pack(pady=(0, 20))
        
        # Botones de acción
        btn_frame = tk.Frame(main_frame, bg="white")
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Button(btn_frame, text="Agregar Familia", command=self.agregar_familia,
                 bg="#10b981", fg="white", font=("Segoe UI", 10),
                 padx=15, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Editar", command=self.editar_familia,
                 bg="#f59e0b", fg="white", font=("Segoe UI", 10),
                 padx=15, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Eliminar", command=self.eliminar_familia,
                 bg="#ef4444", fg="white", font=("Segoe UI", 10),
                 padx=15, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Actualizar", command=self.actualizar_lista,
                 bg="#3b82f6", fg="white", font=("Segoe UI", 10),
                 padx=15, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        # Treeview
        tree_frame = tk.Frame(main_frame, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 10))
        
        scrollbar = tk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree_familias = ttk.Treeview(tree_frame, 
                                         columns=('Dirección', 'Ingreso Mensual'),
                                         show='headings', yscrollcommand=scrollbar.set)
        
        self.tree_familias.heading('Dirección', text='Dirección')
        self.tree_familias.heading('Ingreso Mensual', text='Ingreso Mensual (Q)')
        
        self.tree_familias.column('Dirección', width=400)
        self.tree_familias.column('Ingreso Mensual', width=150)
        
        self.tree_familias.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree_familias.yview)
        
        # Estadísticas
        self.stats_label = tk.Label(main_frame, text="", font=("Segoe UI", 10),
                                    bg="#f9fafb", anchor="w", justify=tk.LEFT,
                                    padx=10, pady=10)
        self.stats_label.pack(fill=tk.X)
        
        # Botón cerrar
        tk.Button(main_frame, text="Cerrar", command=self.cerrar,
                 bg="#6b7280", fg="white", font=("Segoe UI", 10),
                 padx=30, pady=8, cursor="hand2").pack(pady=(10, 0))
        
        # Cargar datos
        self.actualizar_lista()
    
    def actualizar_lista(self):
        # Limpiar árbol
        for item in self.tree_familias.get_children():
            self.tree_familias.delete(item)
        
        # Recargar proyecto
        self.proyecto = self.db.proyectos.find_one({'_id': self.proyecto['_id']})
        familias = self.proyecto.get('familias', [])
        
        # Agregar familias al árbol
        for fam in familias:
            self.tree_familias.insert('', 'end', values=(
                fam.get('direccion', ''),
                f"Q{fam.get('ingresoMensual', 0):,.2f}"
            ), tags=(fam.get('_id'),))
        
        # Actualizar estadísticas
        if familias:
            total = len(familias)
            total_ingresos = sum(f.get('ingresoMensual', 0) for f in familias)
            promedio = total_ingresos / total
            
            stats = f"Estadísticas: {total} familia(s) | "
            stats += f"Ingreso Total: Q{total_ingresos:,.2f} | "
            stats += f"Ingreso Promedio: Q{promedio:,.2f}"
            self.stats_label.config(text=stats)
        else:
            self.stats_label.config(text="No hay familias registradas en este proyecto")
    
    def agregar_familia(self):
        FormularioFamilia(self.window, self.proyecto, self.db, callback=self.actualizar_lista)
    
    def editar_familia(self):
        selected = self.tree_familias.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona una familia para editar")
            return
        
        item = self.tree_familias.item(selected[0])
        familia_id = item['tags'][0]
        
        # Buscar familia por ID
        familia = None
        for fam in self.proyecto['familias']:
            if fam.get('_id') == familia_id:
                familia = fam
                break
        
        if familia:
            FormularioFamilia(self.window, self.proyecto, self.db, familia=familia, 
                             callback=self.actualizar_lista)
    
    def eliminar_familia(self):
        selected = self.tree_familias.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona una familia para eliminar")
            return
        
        if messagebox.askyesno("Confirmar", "¿Estás seguro de eliminar esta familia?"):
            item = self.tree_familias.item(selected[0])
            familia_id = item['tags'][0]
            
            # Eliminar del array usando el ID
            self.db.proyectos.update_one(
                {'_id': self.proyecto['_id']},
                {'$pull': {'familias': {'_id': familia_id}}}
            )
            
            messagebox.showinfo("Éxito", "Familia eliminada correctamente")
            self.actualizar_lista()
    
    def cerrar(self):
        if self.callback:
            self.callback()
        self.window.destroy()

# FORMULARIO DE FAMILIA

class FormularioFamilia:
    def __init__(self, parent, proyecto, db, familia=None, callback=None):
        self.proyecto = proyecto
        self.db = db
        self.familia = familia
        self.callback = callback
        
        # Crear ventana
        self.window = tk.Toplevel(parent)
        self.window.title("Nueva Familia" if not familia else "Editar Familia")
        self.window.geometry("500x350")
        self.window.resizable(False, False)
        self.window.configure(bg="white")
        
        # Centrar ventana
        self.window.transient(parent)
        self.window.grab_set()
        
        self.crear_formulario()
    
    def crear_formulario(self):
        # Frame principal
        main_frame = tk.Frame(self.window, bg="white", padx=30, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        titulo = "Nueva Familia" if not self.familia else "Editar Familia"
        tk.Label(main_frame, text=titulo, font=("Segoe UI", 14, "bold"),
                bg="white", fg="#2563eb").pack(pady=(0, 20))
        
        # Dirección
        tk.Label(main_frame, text="Dirección *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.direccion_entry = tk.Entry(main_frame, font=("Segoe UI", 10))
        self.direccion_entry.pack(fill=tk.X, pady=(0, 5))
        tk.Label(main_frame, text="Ej: Cantón El Mirador, Aldea San Marcos",
                font=("Segoe UI", 8), bg="white", fg="#6b7280",
                anchor="w").pack(fill=tk.X, pady=(0, 15))
        
        # Ingreso Mensual
        tk.Label(main_frame, text="Ingreso Mensual (Q) *", font=("Segoe UI", 10),
                bg="white", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.ingreso_entry = tk.Entry(main_frame, font=("Segoe UI", 10))
        self.ingreso_entry.pack(fill=tk.X, pady=(0, 5))
        tk.Label(main_frame, text="Ingresa el ingreso mensual de la familia en Quetzales",
                font=("Segoe UI", 8), bg="white", fg="#6b7280",
                anchor="w").pack(fill=tk.X, pady=(0, 20))
        
        # Cargar datos si es edición
        if self.familia:
            self.direccion_entry.insert(0, self.familia.get('direccion', ''))
            self.ingreso_entry.insert(0, str(self.familia.get('ingresoMensual', '')))
        
        # Botones
        btn_frame = tk.Frame(main_frame, bg="white")
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(btn_frame, text="Guardar", command=self.guardar,
                 bg="#10b981", fg="white", font=("Segoe UI", 10),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, expand=True, padx=5)
        
        tk.Button(btn_frame, text="Cancelar", command=self.window.destroy,
                 bg="#6b7280", fg="white", font=("Segoe UI", 10),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, expand=True, padx=5)
    
    def guardar(self):
        # Validar campos
        direccion = self.direccion_entry.get().strip()
        ingreso_str = self.ingreso_entry.get().strip()
        
        if not direccion or not ingreso_str:
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        
        try:
            ingreso = float(ingreso_str)
            if ingreso <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "El ingreso mensual debe ser un número positivo")
            return
        
        # Crear documento
        familia_doc = {
            'direccion': direccion,
            'ingresoMensual': ingreso
        }
        
        if self.familia:
            # Actualizar familia existente usando su ID
            familia_doc['_id'] = self.familia['_id']
            
            self.db.proyectos.update_one(
                {'_id': self.proyecto['_id'], 'familias._id': self.familia['_id']},
                {'$set': {
                    'familias.$.direccion': direccion,
                    'familias.$.ingresoMensual': ingreso
                }}
            )
            messagebox.showinfo("Éxito", "Familia actualizada correctamente")
        else:
            # Agregar nueva familia al array con ID único
            familia_doc['_id'] = str(uuid.uuid4())
            
            self.db.proyectos.update_one(
                {'_id': self.proyecto['_id']},
                {'$push': {'familias': familia_doc}}
            )
            messagebox.showinfo("Éxito", "Familia agregada correctamente")
        
        if self.callback:
            self.callback()
        
        self.window.destroy()

# MAIN

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaGestionApp(root)
    
    # Manejar cierre de ventana
    root.protocol("WM_DELETE_WINDOW", app.cerrar_aplicacion)
    
    root.mainloop()