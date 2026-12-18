"""Resolve the shipped Snapmaker U1 profile inheritance for the native headless CLI."""
import json
from pathlib import Path
import sys


def resolve(file):
    leaf=json.loads(file.read_bytes())
    parent=leaf.get("inherits")
    values=resolve(file.with_name(parent+".json")) if parent else {}
    values.update(leaf)
    values.pop("inherits",None)
    return values


def export(resources, destination):
    folder=resources/"profiles/Snapmaker"
    paths=[]
    for family, name in (("machine","Snapmaker U1 (0.4 nozzle)"),
                         ("process","0.08mm Standard @Snapmaker U1 (0.4 nozzle)"),
                         ("filament","Generic PLA @U1 0.4 nozzle")):
        profile=resolve(folder/family/(name+".json"))
        if family=="machine":
            nozzle_diameters=profile["nozzle_diameter"]
        elif "wipe_tower_filament" in profile:
            # CLI normalises each standalone file before combining them and
            # needs the selected machine's nozzle count for tower validation.
            profile["nozzle_diameter"]=nozzle_diameters
        result=destination/(family+".json")
        result.write_text(json.dumps(profile),encoding="utf8")
        if family!="filament":
            paths.append(result)
    return ";".join(map(str,paths))


if __name__=="__main__":
    print(export(Path(sys.argv[1]),Path(sys.argv[2])))
