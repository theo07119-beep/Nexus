"""Webcam opcional e leve: só quando pedirem, resolução baixa, sem travar.

Sem câmera ou sem OpenCV, devolve aviso gracioso — nunca quebra o Nexus.
Nada é enviado pra fora; a foto fica neste PC.
"""

def capturar_leve(largura=320, altura=240):
    """Tenta 1 foto leve da webcam. Retorna (ok, mensagem_ou_caminho)."""
    try:
        import cv2
    except Exception:
        return False, "Webcam opcional não instalada neste PC — o Nexus segue sem câmera, sem travar."
    cap = None
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return False, "Não achei webcam neste PC — tudo bem, sigo sem câmera."
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, largura)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, altura)
        cap.set(cv2.CAP_PROP_FPS, 5)
        ok, frame = cap.read()
        if not ok or frame is None:
            return False, "A webcam não respondeu agora — tento de novo quando você pedir."
        from .config import data_dir
        destino = data_dir() / "webcam-ultima.jpg"
        cv2.imwrite(str(destino), frame)
        return True, str(destino)
    except Exception:
        return False, "A webcam falhou agora — sigo funcionando sem ela."
    finally:
        if cap is not None:
            cap.release()
