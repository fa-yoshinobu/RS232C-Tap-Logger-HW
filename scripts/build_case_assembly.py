"""Rebuild the case STEP and check nominal PCBA-to-case clearance with OCP 7.9.3."""
import json
import re
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label, TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_Editor
from OCP.gp import gp_Trsf, gp_Vec

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "enclosure" / "3d-models"
PCBA = MODELS / "RS232C-Tap-Logger-Rev1-PCBA.step"
CASE = MODELS / "Case_Print_Rev1.step"
OUTPUT = MODELS / "Case_Print_Rev1_Assembly.step"
REPORT = ROOT / "docs" / "verification" / "Rev1" / "case" / "Case_Clearance_2026-11-30.json"
PCB = ROOT / "pcb" / "RS232C-Tap-Logger.kicad_pcb"
OFFSET = (-98.5, 155.0, -1.595)
LIMIT = 1e-6


def seq(fn, *args):
    labels = TDF_LabelSequence()
    fn(*args, labels)
    return list(labels)


def name(label):
    attr = TDataStd_Name()
    return attr.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), attr) else ""


def bbox(shape):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box)
    return tuple(round(x, 4) for x in box.Get())


def read(path):
    doc = TDocStd_Document(TCollection_ExtendedString("BinXCAF"))
    reader = STEPCAFControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.Transfer(doc):
        raise ValueError(f"Could not read {path}")
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    roots = seq(tool.GetFreeShapes)
    if len(roots) != 1:
        raise ValueError(f"Expected one root assembly in {path}")
    return doc, tool, roots[0]


def check(first, second):
    dist = BRepExtrema_DistShapeShape(first, second)
    if not dist.IsDone():
        raise ValueError("CAD distance calculation failed")
    distance = dist.Value()
    overlap = 0.0
    if distance < 1e-7 or dist.InnerSolution():
        common = BRepAlgoAPI_Common(first, second)
        if not common.IsDone():
            raise ValueError("CAD intersection failed")
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(common.Shape(), props)
        overlap = abs(props.Mass())
    return overlap, distance


def main():
    doc, tool, board = read(PCBA)
    case_doc, case_tool, case_root = read(CASE)
    board_items = seq(tool.GetComponents_s, board)
    if not board_items:
        raise ValueError("Expected a populated KiCad STEP")
    # Rev1 leaves R66 unpopulated; the source STEP includes its model.
    for item in board_items:
        if name(item) == "R66":
            tool.RemoveComponent(item)
    board_items = seq(tool.GetComponents_s, board)

    assembly = tool.NewShape()
    TDataStd_Name.Set_s(assembly, TCollection_ExtendedString("RS232C-Tap-Logger-Rev1-Case-Assembly"))
    if not XCAFDoc_Editor.Extract_s(case_root, assembly):
        raise ValueError("Could not copy the case assembly")
    copied_case, = seq(tool.GetComponents_s, assembly)
    definition = TDF_Label()
    if not tool.GetReferredShape_s(copied_case, definition):
        raise ValueError("Could not resolve the copied case")
    case_items = {name(item): tool.GetShape_s(item) for item in seq(tool.GetComponents_s, definition)}
    case_source = {name(item): case_tool.GetShape_s(item)
                   for item in seq(case_tool.GetComponents_s, case_root)}
    if set(case_items) != {"Tray", "Lid"} or any(
            bbox(shape) != bbox(case_source[title]) for title, shape in case_items.items()):
        raise ValueError("Case geometry or placement differs from the source")

    transform = gp_Trsf()
    transform.SetTranslation(gp_Vec(*OFFSET))
    location = TopLoc_Location(transform)
    TDataStd_Name.Set_s(board, TCollection_ExtendedString(PCBA.stem))
    instance = tool.AddComponent(assembly, board, location)
    TDataStd_Name.Set_s(instance, TCollection_ExtendedString(PCBA.stem))
    tool.UpdateAssemblies()

    def compare(part, shape, other, other_shape):
        if not BRepCheck_Analyzer(shape).IsValid():
            raise ValueError(f"Invalid model: {part}")
        overlap, distance = check(shape, other_shape)
        return dict(part=part, case=other, overlap_mm3=overlap, clearance_mm=distance)

    pairs = []
    for index, item in enumerate(board_items, 1):
        shape = tool.GetShape_s(item).Moved(location)
        part = name(item)
        if part.startswith("=>["):
            reference = TDF_Label()
            if not tool.GetReferredShape_s(item, reference):
                raise ValueError("Could not resolve the unnamed PCBA item")
            part = name(reference)
        for title, case_shape in case_items.items():
            pairs.append(compare(part, shape, title, case_shape))
        if index % 20 == 0:
            print(f"Checked {index}/{len(board_items)} PCBA items", flush=True)
    pairs.append(compare("Tray", case_items["Tray"], "Lid", case_items["Lid"]))
    interferences = [pair for pair in pairs if pair["overlap_mm3"] > LIMIT]
    print(f"{len(board_items)} PCBA items, {len(pairs)} pairs, {len(interferences)} interferences", flush=True)
    for pair in interferences:
        print(pair, flush=True)

    with TemporaryDirectory(dir=MODELS) as directory:
        output = Path(directory) / OUTPUT.name
        writer = STEPCAFControl_Writer()
        if not writer.Transfer(assembly) or writer.Write(str(output)) != IFSelect_RetDone:
            raise ValueError("Could not export the STEP assembly")
        # Remove trailing whitespace from OCC's wrapped entity records.
        output.write_bytes(re.sub(rb"[ \t]+(?=\r?\n)", b"", output.read_bytes()))
        reopened_doc, reopened, reopened_root = read(output)
        groups = {}
        for item in seq(reopened.GetComponents_s, reopened_root):
            group = TDF_Label()
            if not reopened.GetReferredShape_s(item, group):
                raise ValueError("Could not resolve STEP group")
            groups[name(group)] = (item, group)
        if set(groups) != {"Case_Print_Rev1", PCBA.stem}:
            raise ValueError(f"Unexpected STEP groups: {list(groups)}")
        reopened_count = 0
        for instance, group in groups.values():
            if not BRepCheck_Analyzer(reopened.GetShape_s(instance)).IsValid():
                raise ValueError(f"Invalid exported group: {name(group)}")
            reopened_count += len(seq(reopened.GetComponents_s, group))
        if reopened_count != len(board_items) + len(case_items):
            raise ValueError("Exported STEP item count differs from the inputs")

        files = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in (PCB, PCBA, CASE)}
        files[str(OUTPUT.relative_to(ROOT))] = sha256(output.read_bytes()).hexdigest()
        report = dict(item_count=len(board_items), pair_count=len(pairs), interferences=interferences,
                      pairs=pairs, method="OpenCASCADE 7.9.3; current KiCad PCBA (R66 DNP omitted) "
                      "and existing Tray/Lid; "
                      f"assembly translation {OFFSET} mm; interference threshold {LIMIT} mm3; nominal models only",
                      assembly_readback_items=reopened_count, sha256=files)
        output.replace(OUTPUT)
        REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
