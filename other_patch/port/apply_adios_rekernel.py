#!/usr/bin/env python3
"""Integrate ADIOS I/O scheduler and Re:Kernel into the Ace 6 kernel tree."""
import pathlib
import shutil
import sys

tree = pathlib.Path(sys.argv[1])
port = pathlib.Path(sys.argv[2])

# ---- ADIOS I/O scheduler ----
shutil.copyfile(port / "adios.c", tree / "block" / "adios.c")

mk = tree / "block" / "Makefile"
s = mk.read_text()
if "CONFIG_MQ_IOSCHED_ADIOS" not in s:
    mk.write_text(s.rstrip("\n") + "\nobj-$(CONFIG_MQ_IOSCHED_ADIOS)\t+= adios.o\n")

kc = tree / "block" / "Kconfig.iosched"
s = kc.read_text()
if "config MQ_IOSCHED_ADIOS" not in s:
    block = '''config MQ_IOSCHED_ADIOS
\ttristate "Adaptive Deadline I/O scheduler"
\tdefault m
\thelp
\t  The Adaptive Deadline I/O Scheduler (ADIOS) is a multi-queue I/O
\t  scheduler with learning-based adaptive latency control.

config MQ_IOSCHED_DEFAULT_ADIOS
\tbool "Enable ADIOS I/O scheduler as default MQ I/O scheduler"
\tdepends on MQ_IOSCHED_ADIOS=y
\tdefault n
\thelp
\t  Enable the ADIOS I/O scheduler as the default scheduler for MQ I/O.

'''
    anchor = "config IOSCHED_BFQ"
    assert anchor in s, "Kconfig.iosched anchor missing"
    kc.write_text(s.replace(anchor, block + anchor, 1))

# ---- Re:Kernel ----
dst = tree / "drivers" / "rekernel"
dst.mkdir(parents=True, exist_ok=True)
for f in ("Kconfig", "Makefile", "rekernel.c", "rekernel.h"):
    shutil.copyfile(port / "rekernel" / f, dst / f)

dk = tree / "drivers" / "Kconfig"
s = dk.read_text()
if 'source "drivers/rekernel/Kconfig"' not in s:
    anchor = 'source "drivers/cdx/Kconfig"'
    assert anchor in s, "drivers/Kconfig anchor missing"
    dk.write_text(s.replace(anchor, anchor + '\n\nsource "drivers/rekernel/Kconfig"', 1))

dm = tree / "drivers" / "Makefile"
s = dm.read_text()
if "CONFIG_REKERNEL" not in s:
    dm.write_text(s.rstrip("\n") + "\nobj-$(CONFIG_REKERNEL)\t+= rekernel/\n")

print("ADIOS + Re:Kernel integrated")
