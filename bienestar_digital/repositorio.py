"""repositorio.py - Persistencia de datos en un archivo JSON.

Es la única capa que lee y escribe archivos de datos. El resto del sistema
trabaja con objetos inmutables (modelos) y no sabe cómo se guardan.

Si se crea con ``ruta=None`` el repositorio vive solo en memoria (se usa en el
modo demostración y en las pruebas, para no tocar los datos reales).
"""

import json
import os
from dataclasses import asdict
from pathlib import Path

from .modelos import RegistroUso, RespuestaCuestionario, Usuario

VERSION_FORMATO = 1


class ErrorDatos(Exception):
    """El archivo de datos está dañado o tiene un formato inesperado."""


class RepositorioJSON:
    def __init__(self, ruta=None):
        self.ruta = Path(ruta) if ruta is not None else None
        self._usuarios = {}        # id -> Usuario
        self._registros = {}       # (usuario_id, fecha, categoria) -> RegistroUso
        self._cuestionarios = {}   # (usuario_id, fecha) -> RespuestaCuestionario
        self.cargar()

    # ------------------------------------------------------------------
    # Lectura y escritura del archivo
    # ------------------------------------------------------------------
    def cargar(self):
        """Lee el archivo JSON. Si no existe todavía, empieza vacío."""
        if self.ruta is None or not self.ruta.exists():
            return
        try:
            contenido = json.loads(self.ruta.read_text(encoding="utf-8"))
            for d in contenido.get("usuarios", []):
                usuario = Usuario(**d)
                self._usuarios[usuario.id] = usuario
            for d in contenido.get("registros", []):
                registro = RegistroUso(**d)
                self._registros[(registro.usuario_id, registro.fecha, registro.categoria)] = registro
            for d in contenido.get("cuestionarios", []):
                cuestionario = RespuestaCuestionario(d["usuario_id"], d["fecha"], tuple(d["respuestas"]))
                self._cuestionarios[(cuestionario.usuario_id, cuestionario.fecha)] = cuestionario
        except (json.JSONDecodeError, TypeError, KeyError, AttributeError) as error:
            raise ErrorDatos(
                f"No se pudo leer '{self.ruta}'. Revisa el archivo o bórralo para empezar de cero. ({error})"
            ) from error

    def guardar(self):
        """Escribe todo en el archivo. Se escribe primero un temporal y luego se reemplaza,
        así un corte de energía a mitad de la escritura no deja el archivo a medias."""
        if self.ruta is None:
            return
        contenido = {
            "version": VERSION_FORMATO,
            "usuarios": [asdict(u) for u in self._usuarios.values()],
            "registros": [asdict(r) for r in self._registros.values()],
            "cuestionarios": [
                {"usuario_id": c.usuario_id, "fecha": c.fecha, "respuestas": list(c.respuestas)}
                for c in self._cuestionarios.values()
            ],
        }
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = self.ruta.with_suffix(".tmp")
        temporal.write_text(json.dumps(contenido, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temporal, self.ruta)

    # ------------------------------------------------------------------
    # Usuarios
    # ------------------------------------------------------------------
    def agregar_usuario(self, usuario):
        self._usuarios[usuario.id] = usuario
        self.guardar()

    def obtener_usuario(self, usuario_id):
        return self._usuarios.get(usuario_id)

    def listar_usuarios(self, origen=None):
        """Usuarios ordenados por nombre. `origen` = "real", "demo" o None (todos)."""
        usuarios = (u for u in self._usuarios.values() if origen in (None, u.origen))
        return tuple(sorted(usuarios, key=lambda u: u.nombre.lower()))

    def ids_usuarios(self):
        return set(self._usuarios)

    # ------------------------------------------------------------------
    # Registros de uso
    # ------------------------------------------------------------------
    def registros_de(self, usuario_id):
        return tuple(r for r in self._registros.values() if r.usuario_id == usuario_id)

    def todos_los_registros(self):
        return tuple(self._registros.values())

    def hay_registros_en(self, usuario_id, fecha):
        return any(k[0] == usuario_id and k[1] == fecha for k in self._registros)

    def reemplazar_dia(self, usuario_id, fecha, registros_nuevos):
        """Borra lo que había ese día para el usuario y guarda los registros nuevos."""
        claves_viejas = [k for k in self._registros if k[0] == usuario_id and k[1] == fecha]
        for clave in claves_viejas:
            del self._registros[clave]
        for r in registros_nuevos:
            self._registros[(r.usuario_id, r.fecha, r.categoria)] = r
        self.guardar()

    # ------------------------------------------------------------------
    # Cuestionarios
    # ------------------------------------------------------------------
    def agregar_cuestionario(self, cuestionario):
        self._cuestionarios[(cuestionario.usuario_id, cuestionario.fecha)] = cuestionario
        self.guardar()

    def todos_los_cuestionarios(self):
        return tuple(self._cuestionarios.values())

    def cuestionarios_de(self, usuario_id):
        return tuple(c for c in self._cuestionarios.values() if c.usuario_id == usuario_id)

    def ultimo_cuestionario(self, usuario_id):
        """El cuestionario más reciente del usuario, o None."""
        propios = self.cuestionarios_de(usuario_id)
        return max(propios, key=lambda c: c.fecha) if propios else None

    # ------------------------------------------------------------------
    # Importación masiva (datos de demostración)
    # ------------------------------------------------------------------
    def importar(self, usuarios, registros, cuestionarios):
        """Agrega o actualiza muchos datos y guarda una sola vez."""
        for usuario in usuarios:
            self._usuarios[usuario.id] = usuario
        for r in registros:
            self._registros[(r.usuario_id, r.fecha, r.categoria)] = r
        for c in cuestionarios:
            self._cuestionarios[(c.usuario_id, c.fecha)] = c
        self.guardar()
