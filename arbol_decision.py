from __future__ import annotations
from typing import Any, Dict, Optional
from nodos import NodoArbol, NodoPregunta, NodoRespuesta

class ArbolDecision:
    def __init__(self, raiz: Optional[NodoArbol] = None) -> None:
        self.raiz: NodoArbol = raiz if raiz is not None else self.crear_arbol_por_defecto()
        self.nodo_actual: NodoArbol = self.raiz

    @staticmethod
    def crear_arbol_por_defecto() -> NodoPregunta:
        return NodoPregunta(
            texto="Es un animal?",
            rama_si=NodoRespuesta("Perro"),
            rama_no=NodoRespuesta("Computadora"),
        )
    def reiniciar_partida(self) -> NodoArbol:
        self.nodo_actual = self.raiz
        return self.nodo_actual

    def responder (self, es_si: bool) -> NodoArbol:
        if isinstance(self.nodo_actual, NodoPregunta):
            self.nodo_actual = self.nodo_actual.avanzar(es_si)
        return self.nodo_actual

    def aprender(self, respuesta_corr: str, new_preg: str, resp_new_si: bool) -> NodoPregunta:
        resp_lim = respuesta_corr.strip()
        preg_lim = new_preg.strip()
        if not resp_lim:
            raise ValueError("La respuesta correcta no puede estar vacia")
        if not preg_lim:
            raise ValueError("La pregunta no puede estar vacia")
        if not isinstance(self.nodo_actual, NodoRespuesta):
            raise RuntimeError("Solo se puede aprender cuando se esta en un nodo respuesta")
        nodo_ant = self.nodo_actual
        new_nodo_resp = NodoRespuesta(resp_lim)
        if resp_new_si:
            new_nodo_preg = NodoPregunta(texto=preg_lim, rama_si=new_nodo_resp, rama_no=nodo_ant)
        else:
            new_nodo_preg = NodoPregunta(texto=preg_lim, rama_si=nodo_ant, rama_no=new_nodo_resp)
        self._remplazar_nodo_actual(new_nodo_preg)
        self.nodo_actual = new_nodo_preg
        return new_nodo_preg
    def _remplazar_nodo_actual(self, new_nodo: NodoArbol) -> None:
        if self.nodo_actual is self.raiz:
            self.raiz = new_nodo
            return
        padre = self._buscar_padre(self.raiz, self.nodo_actual)
        if padre is None:
            raise RuntimeError("No se encontro el nodo padre para actualizar el arbol")
        if padre.rama_si is self.nodo_actual:
            padre.rama_si = new_nodo
        elif padre.rama_no is self.nodo_actual:
            padre.rama_no = new_nodo
        else:
            raise RuntimeError("El nodo actual no coincide con ninguna rama del padre")
    def _buscar_padre(self, act: NodoArbol, obj: NodoArbol) -> Optional[NodoArbol]:
        if isinstance(act, NodoPregunta):
            if act.rama_si is obj or act.rama_no is obj:
                return act
            enc_si = self._buscar_padre(act.rama_si, obj)
            if enc_si is not None:
                return enc_si
            return self._buscar_padre(act.rama_no, obj)
        return None
    def estats(self) -> Dict[str, int]:
        nodos, pregs, hojas = self.raiz.contar_nodos()
        return {
            "nodos": nodos,
            "preguntas": pregs,
            "hojas": hojas,
        }

    def a_dicc(self) -> Dict[str, Any]:
        return {
            "version": 1,
            "juego": "Adivina en que estoy pensando",
            "raiz": self.raiz.a_diccionario(),
        }
    @classmethod
    def desd_dicc(cls, data: Dict[str, Any]) -> ArbolDecision:
        if not isinstance(data, dict) or "raiz" not in data:
            raise ValueError("El Archivo JSON no contiene la estructura 'raiz' esperada")
        raiz = NodoArbol.desde_diccionario(data["raiz"])
        return cls(raiz=raiz)