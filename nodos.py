from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict
class NodoArbol(ABC):
    def __init__(self, texto: str) -> None:
        self.texto = texto.strip()

    @abstractmethod
    def es_hoja(self) -> bool:
        pass
    @abstractmethod
    def contar_nodos (self) -> tuple[int, int, int]:
        pass
    @abstractmethod
    def a_diccionario (self) -> Dict[str, Any]:
        pass
    @classmethod
    def desde_diccionario(cls, data: Dict[str, Any]) -> NodoArbol:
        if not isinstance(data, dict):
            raise ValueError ("Cada nodo debe ser un JSON (diccionario)")
        tipo = data.get("tipo")
        texto = data.get("texto")
        if not isinstance(texto, str) or not texto.strip():
            raise ValueError ("Cada nodo debe tener un campo 'texto' no vacio")
        if tipo == "respuesta":
            return NodoRespuesta(texto=texto)
        if tipo == "pregunta":
            if "si" not in data or "no" not in data:
                raise ValueError ("Un nodo pregunta debe tener las claves si y no")
            rama_si = cls.desde_diccionario(data["si"])
            rama_no = cls.desde_diccionario(data["no"])
            return NodoPregunta(texto=texto,rama_si=rama_si,rama_no=rama_no)
        raise ValueError(f"Tipo de nodo desconocido {tipo}")

class NodoRespuesta(NodoArbol):
    def __init__(self, texto: str) -> None:
        super().__init__(texto)
    def es_hoja(self) -> bool:
        return True
    def contar_nodos (self) -> tuple[int, int, int]:
        return (1, 0, 1)
    def a_diccionario(self) -> Dict[str, Any]:
        return {
            "tipo": "respuesta",
            "texto": self.texto,
        }
class NodoPregunta(NodoArbol):
    def __init__(self, texto: str, rama_si: NodoArbol, rama_no: NodoArbol) -> None:
        super().__init__(texto)
        self.rama_si: NodoArbol = rama_si
        self.rama_no: NodoArbol = rama_no

    def es_hoja(self) -> bool:
        return False

    def contar_nodos (self) -> tuple[int, int, int]:
        n_si, p_si, h_si = self.rama_si.contar_nodos()
        n_no, p_no, h_no = self.rama_no.contar_nodos()
        return (1 + n_si + n_no, 1+ p_si + p_no, h_si + h_no)

    def avanzar(self, respuesta_si: bool) -> NodoArbol:
        return self.rama_si if respuesta_si else self.rama_no

    def a_diccionario(self) -> Dict[str, Any]:
        return {
            "tipo": "pregunta",
            "texto": self.texto,
            "si": self.rama_si.a_diccionario(),
            "no": self.rama_no.a_diccionario(),
        }
