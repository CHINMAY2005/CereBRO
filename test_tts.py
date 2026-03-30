import pyttsx3
import threading
import pythoncom

def worker():
    print('Worker started')
    pythoncom.CoInitialize()
    engine = pyttsx3.init()
    engine.say('testing voice from thread')
    try:
        engine.runAndWait()
        print('Worker done')
    except Exception as e:
        print('Error:', e)
    finally:
        pythoncom.CoUninitialize()

t = threading.Thread(target=worker)
t.start()
t.join()
