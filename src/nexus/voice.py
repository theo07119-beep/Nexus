"""Voz opcional: usa o que estiver instalado; nunca finge ouvir."""
def status():
    try:
        import speech_recognition  # noqa
        return True,"Reconhecimento de voz disponível."
    except Exception:
        return False,"Instale um motor de voz local para wake word/Voice ID; sem ele, o Nexus não finge ouvir."
