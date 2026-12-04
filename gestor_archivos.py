from __future__ import annotations
import json
import os
from json import JSONDecodeError
from typing import Optional
from arbol_decision import ArbolDecision

class ErrorArchivoArbol(Exception):
    pass
class GestorArchivosJSON:
    def __init__(self, ruta_act: Optional[str] = None) -> None:
        self.ruta_act: Optional[str] = ruta_act
    def cargar_arbol(self, ruta_arch: str) -> ArbolDecision:
        if not ruta_arch or not isinstance(ruta_arch, str):
            raise ErrorArchivoArbol("No se selecciono una ruta de archivo valida")
        if not os.path.exists(ruta_arch):
            raise ErrorArchivoArbol(f"El archivo no existe:\n{ruta_arch}")
        if not os.path.isfile(ruta_arch):
            raise ErrorArchivoArbol(f"La ruta seleccionada no es un archivo:\n{ruta_arch}")
        if os.path.getsize(ruta_arch) == 0:
            raise ErrorArchivoArbol("El archivo esta vacio")
        try:
            with open(ruta_arch, "r", encoding="utf-8") as archivo:
                cont = json.load(archivo)
        except UnicodeDecodeError as exc:
            raise ErrorArchivoArbol("El archivo no tiene una codificacion de texto valida (UTF-8)") from exc
        except json.JSONDecodeError as exc:
            raise ErrorArchivoArbol(f"El Archivo JSON esta dañado o mal formado: \n{exc}") from exc
        except OSError as exc:
            raise ErrorArchivoArbol(f"No se pudo leer el archivo:\n{exc}") from exc
        try:
            arbol = ArbolDecision.desd_dicc(cont)
        except(ValueError, KeyError, TypeError) as exc:
            raise ErrorArchivoArbol(f"El formato del JSON es incorrecto:\n{exc}") from exc
        self.ruta_act = ruta_arch
        return arbol
    def guardar_arbol(self, arbol: ArbolDecision, ruta_arch: Optional[str] = None) -> str:
        dest = ruta_arch or self.ruta_act
        if not dest:
            raise ErrorArchivoArbol("No hay un destino configurado para guardar")
        if not dest.lower().endswith(".json"):
            dest = f"{dest}.json"
        try:
            carp = os.path.dirname(dest)
            if carp:
                os.makedirs(carp, exist_ok=True)
            datos = arbol.a_dicc()
            with open(dest, "w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=4)
        except OSError as exc:
            raise ErrorArchivoArbol(f"No se pudo guardar:\n{exc}") from exc
        self.ruta_act = dest
        return dest