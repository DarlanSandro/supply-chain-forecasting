"""
Script: 00_diagnostico_ambiente.py
Diagnóstico inicial do ambiente Python para o projeto de previsão de demanda.
"""

import ctypes
import os
import subprocess
import sys


def obter_memoria_ram_windows():
    """Obtém a memória RAM total e disponível no Windows usando a biblioteca padrão ctypes."""
    class StatusMemoria(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    status_memoria = StatusMemoria()
    status_memoria.dwLength = ctypes.sizeof(StatusMemoria)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status_memoria))

    ram_total_gb = status_memoria.ullTotalPhys / (1024 ** 3)
    ram_disponivel_gb = status_memoria.ullAvailPhys / (1024 ** 3)
    return ram_total_gb, ram_disponivel_gb


def executar_diagnostico():
    """Executa todas as verificações obrigatórias do ambiente."""
    print("=== 1. VERSÃO DO PYTHON ===")
    print(f"Versão completa: {sys.version}")
    print(f"Executável em uso: {sys.executable}\n")

    print("=== 2. VERIFICAÇÃO DE BIBLIOTECAS ===")
    # Verificação individual com try/except para cada biblioteca solicitada
    try:
        import numpy
        print(f"numpy: OK versão {numpy.__version__}")
    except ImportError:
        print("numpy: AUSENTE")

    try:
        import pandas
        print(f"pandas: OK versão {pandas.__version__}")
    except ImportError:
        print("pandas: AUSENTE")

    try:
        import matplotlib
        print(f"matplotlib: OK versão {matplotlib.__version__}")
    except ImportError:
        print("matplotlib: AUSENTE")

    try:
        import sklearn
        print(f"scikit-learn: OK versão {sklearn.__version__}")
    except ImportError:
        print("scikit-learn: AUSENTE")

    try:
        import scipy
        print(f"scipy: OK versão {scipy.__version__}")
    except ImportError:
        print("scipy: AUSENTE")

    try:
        import statsmodels
        print(f"statsmodels: OK versão {statsmodels.__version__}")
    except ImportError:
        print("statsmodels: AUSENTE")

    try:
        import joblib
        print(f"joblib: OK versão {joblib.__version__}")
    except ImportError:
        print("joblib: AUSENTE")

    print("\n=== 3. TESTE DE ACESSO À INTERNET VIA PIP ===")
    # Tenta instalar um pacote leve (six) via pip no mesmo ambiente Python
    pacote_teste = "six"
    resultado_pip = subprocess.run(
        [sys.executable, "-m", "pip", "install", pacote_teste],
        capture_output=True,
        text=True,
    )
    if resultado_pip.returncode == 0:
        print(f"Instalação de '{pacote_teste}' via pip: FUNCIONOU")
        print("Saída resumida do pip:")
        print(resultado_pip.stdout.strip())
    else:
        print(f"Instalação de '{pacote_teste}' via pip: FALHOU")
        print("Mensagem exata do erro:")
        print(resultado_pip.stderr.strip() or resultado_pip.stdout.strip())

    print("\n=== 4. RECURSOS COMPUTACIONAIS ===")
    nucleos_cpu = os.cpu_count()
    print(f"Núcleos de CPU (os.cpu_count()): {nucleos_cpu}")

    try:
        ram_total_gb, ram_disponivel_gb = obter_memoria_ram_windows()
        print(f"Memória RAM total: {ram_total_gb:.2f} GB")
        print(f"Memória RAM disponível: {ram_disponivel_gb:.2f} GB")
    except Exception as erro_ram:
        print(f"Erro ao obter memória RAM: {erro_ram}")

    print("\n=== 5. LIMITAÇÕES DO AMBIENTE ===")
    print(
        "Execução realizada em scripts Python no terminal local (.venv), "
        "sem limite fixo de tempo por célula (não é um notebook hospedado em nuvem)."
    )


if __name__ == "__main__":
    executar_diagnostico()
