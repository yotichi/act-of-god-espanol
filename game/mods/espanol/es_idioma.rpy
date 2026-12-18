# Plugin de traducción al español de Act of God. Generado por Traductor AOG; no lo edites a mano.
# Agrega el idioma "spanish" sin modificar archivos del juego. Para quitarlo, borra la carpeta mods/espanol.

init 999 python:
    import re as _es_re
    import os as _es_os2
    import traceback as _es_tb

    _ES_DIAG_ACTIVO = False
    _ES_DIAG = _es_os2.path.join(config.gamedir, "mods", "espanol", "es_diagnostico.txt")

    def _es_diag(msg):
        if not _ES_DIAG_ACTIVO:
            return
        try:
            with open(_ES_DIAG, "a", encoding="utf-8") as _f:
                _f.write(msg + "\n")
        except Exception:
            pass

    if _ES_DIAG_ACTIVO:
        try:
            open(_ES_DIAG, "w", encoding="utf-8").close()
        except Exception:
            pass
    _es_diag("plugin cargado")

    class _EsIdioma(str):
        """Código de idioma "spanish" que el juego trata como "english" en sus comparaciones
        (fuentes, espaciados, botones), pero que usa las traducciones al español.
        Se guarda como texto normal, así que quitar el plugin no rompe las preferencias."""
        __slots__ = ()

        def __eq__(self, otro):
            if isinstance(otro, str):
                return str.__eq__(str(self), str(otro)) or str.__eq__("english", str(otro))
            return NotImplemented

        def __ne__(self, otro):
            r = self.__eq__(otro)
            return r if r is NotImplemented else not r

        __hash__ = str.__hash__

        def __reduce__(self):
            return (str, (str(self),))

    def _es_es_espanol(lang):
        return lang is not None and isinstance(lang, str) and str.__eq__(str(lang), "spanish")

    # Fuentes del juego sin tildes ni ñ: en español se cambian por otras del mismo juego que sí las tienen.
    _ES_FUENTES_EXTRA = {
        "font/DOSMyungjo.ttf": "font/neodgm.ttf",
        "font/DOSIyagiBoldface.ttf": "font/neodgm.ttf",
        "font/DOSSaemmul.ttf": "font/PixelifySansRegular.ttf",
    }

    def _es_al_cambiar_idioma():
        p = renpy.game.preferences
        if _es_es_espanol(p.language) and not isinstance(p.language, _EsIdioma):
            p.language = _EsIdioma("spanish")
        try:
            apply_jp_font_replace()          # aplica las fuentes del inglés
        except Exception:
            pass
        m = config.font_replacement_map
        for src, dst in _ES_FUENTES_EXTRA.items():
            for b in (False, True):
                for i in (False, True):
                    m[(src, b, i)] = (dst, b, i)

    try:
        config.language_callbacks["spanish"].append(_es_al_cambiar_idioma)
        _es_diag("callback de idioma registrado")
    except Exception:
        _es_diag("error callback idioma:\n" + _es_tb.format_exc())

    # Tablas del juego con valores por idioma: el español usa los del inglés.
    def _es_copiar_ajustes_ingles():
        idiomas = {None, "english", "japanese"}
        for nombre, valor in list(vars(store).items()):
            if not isinstance(valor, dict) or not valor:
                continue
            try:
                claves = list(valor.keys())
                if all(k in idiomas for k in claves) and "english" in claves:
                    valor.setdefault("spanish", valor["english"])
                elif all(isinstance(k, tuple) and k and k[0] in idiomas for k in claves):
                    for k in claves:
                        if k[0] == "english":
                            valor.setdefault(("spanish",) + k[1:], valor[k])
            except Exception:
                pass

    _es_copiar_ajustes_ingles()

    # En Configuración, el botón del inglés no debe verse marcado cuando el idioma es español.
    try:
        _es_language_get_selected = Language.get_selected

        def _es_get_selected(self):
            actual = _preferences.language
            if isinstance(actual, _EsIdioma) and self.language is not None:
                return str.__eq__(str(actual), str(self.language))
            return _es_language_get_selected(self)

        Language.get_selected = _es_get_selected
    except Exception:
        pass

    # Botón "ESP" en Configuración → Idioma (la fila está en la pantalla game_menu). Se agrega en memoria
    # justo cuando Ren'Py prepara el bucle de botones para mostrarlo; no se modifica ningún archivo.
    import renpy.sl2.slast as _es_sl
    _ES_PATRON_BOTON = _es_re.compile(r'\(_\("ENGLISH"\),\s*"english",\s*\d+,\s*("[^"]*")\),')

    def _es_ajustar_for(nodo):
        expr = getattr(nodo, "expression", None)
        if isinstance(expr, str) and "ENGLISH" in expr and '"spanish"' not in expr:
            nuevo = _ES_PATRON_BOTON.sub(
                lambda m: '(_("ENG"), "english", 27, %s), (_("ESP"), "spanish", 27, %s),' % (m.group(1), m.group(1)),
                expr, count=1)
            if nuevo != expr:
                nodo.expression = nuevo
                _es_diag("botón ESP agregado (serial %s)" % getattr(nodo, "serial", "?"))
            else:
                _es_diag("fila de idiomas encontrada pero con otro formato: %r" % expr[:300])

    try:
        _es_prepare_original = getattr(_es_sl.SLFor.prepare, "_es_original", _es_sl.SLFor.prepare)

        def _es_for_prepare(self, analysis):
            try:
                _es_ajustar_for(self)
            except Exception:
                _es_diag("error al ajustar el botón:\n" + _es_tb.format_exc())
            return _es_prepare_original(self, analysis)

        _es_for_prepare._es_original = _es_prepare_original
        _es_sl.SLFor.prepare = _es_for_prepare
        _es_diag("preparación de bucles interceptada")
    except Exception:
        _es_diag("error al interceptar:\n" + _es_tb.format_exc())

    # Si Steam está en español, el juego parte en español la primera vez (en vez de inglés).
    try:
        _es_steam = store.steam_language
        _es_steam_original = _es_steam.apply_ui_language

        def _es_apply_ui_language():
            try:
                pers = store.persistent
                if not pers.language_initialized and not pers.manual_language_selected:
                    steam = store.achievement.steam
                    idioma_steam = steam.get_steam_ui_language() if steam is not None else None
                    if idioma_steam in ("spanish", "latam"):
                        _es_steam.applied = True
                        renpy.change_language("spanish")
                        pers.language_initialized = True
                        renpy.save_persistent()
                        return
            except Exception:
                pass
            return _es_steam_original()

        _es_steam.apply_ui_language = _es_apply_ui_language
    except Exception:
        pass
