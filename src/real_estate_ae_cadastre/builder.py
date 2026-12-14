#!/usr/bin/env python3
"""
Real Estate After Effects Callouts & Lot Boundary Builder (`real-estate-ae-callouts`)
100% Python stdlib, portable across Windows & macOS, <200ms Tier-1 Live CEP execution.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any

PALETTES: dict[str, dict[str, list[float]]] = {
    "brass": {
        "accent": [0.831, 0.686, 0.447],      # #D4AF72 Warm Brushed Brass
        "muted": [0.788, 0.643, 0.416],       # #C9A46A
        "text_main": [0.969, 0.961, 0.941],   # #F7F5F0 Warm Ivory
        "text_sub": [1.0, 1.0, 1.0],
        "bg": [0.043, 0.047, 0.055],
    },
    "ivory": {
        "accent": [0.961, 0.949, 0.922],      # #F5F2EB Architectural Chalk
        "muted": [0.784, 0.765, 0.722],       # #C8C3B8 Stone
        "text_main": [1.0, 1.0, 1.0],
        "text_sub": [0.88, 0.87, 0.84],
        "bg": [0.055, 0.058, 0.065],
    },
    "emerald": {
        "accent": [0.275, 0.765, 0.557],      # #46C38E Survey Emerald
        "muted": [0.210, 0.620, 0.450],
        "text_main": [0.957, 0.973, 0.965],
        "text_sub": [1.0, 1.0, 1.0],
        "bg": [0.038, 0.052, 0.048],
    },
}


def parse_points(raw: str | None, comp_w: int, comp_h: int) -> list[list[float]]:
    if raw and raw.strip():
        pts: list[list[float]] = []
        for chunk in raw.split(";"):
            chunk = chunk.strip()
            if not chunk:
                continue
            parts = [p.strip() for p in chunk.split(",")]
            if len(parts) != 2:
                raise ValueError(f"Invalid point '{chunk}', expected 'x,y'")
            pts.append([float(parts[0]), float(parts[1])])
        if len(pts) < 3:
            raise ValueError("At least 3 polygon points are required for lot-boundary.")
        return pts
    # Default perspective architectural trapezoid scaled cleanly to 9:16 or 16:9
    if comp_h >= comp_w:
        return [
            [round(comp_w * 0.24), round(comp_h * 0.42)],
            [round(comp_w * 0.76), round(comp_h * 0.39)],
            [round(comp_w * 0.85), round(comp_h * 0.57)],
            [round(comp_w * 0.17), round(comp_h * 0.60)],
        ]
    return [
        [round(comp_w * 0.28), round(comp_h * 0.38)],
        [round(comp_w * 0.72), round(comp_h * 0.35)],
        [round(comp_w * 0.81), round(comp_h * 0.64)],
        [round(comp_w * 0.20), round(comp_h * 0.67)],
    ]


def parse_specs(raw: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    for chunk in raw.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "|" in chunk:
            val, lbl = chunk.split("|", 1)
            items.append({"value": val.strip(), "label": lbl.strip()})
        else:
            items.append({"value": chunk, "label": ""})
    return items[:5]


def parse_pins(raw: str) -> list[dict[str, Any]]:
    pins: list[dict[str, Any]] = []
    for chunk in raw.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = [p.strip() for p in chunk.split("|")]
        coords = [float(c.strip()) for c in parts[0].split(",")]
        if len(coords) != 2:
            raise ValueError(f"Invalid pin coordinates in '{chunk}'")
        label = parts[1] if len(parts) > 1 else "POINT D'INTÉRÊT"
        dist = parts[2] if len(parts) > 2 else ""
        pins.append({"x": coords[0], "y": coords[1], "label": label, "dist": dist})
    return pins


def generate_jsx(cfg: dict[str, Any]) -> str:
    cfg_json = json.dumps(cfg, ensure_ascii=False)
    return f"""// Auto-generated ES3 ExtendScript by real-estate-ae-callouts
(function () {{
  var CFG = {cfg_json};

  function setEase(prop, k1OutInf, k2InInf) {{
    if (prop.numKeys < 2) return;
    var vt = prop.propertyValueType;
    var eLin = new KeyframeEase(0, 33.33);
    var eOut = new KeyframeEase(0, k1OutInf);
    var eIn = new KeyframeEase(0, k2InInf);
    var aLin, aOut, aIn;
    if (vt === PropertyValueType.ThreeD) {{
      aLin = [eLin, eLin, eLin]; aOut = [eOut, eOut, eOut]; aIn = [eIn, eIn, eIn];
    }} else if (vt === PropertyValueType.TwoD) {{
      aLin = [eLin, eLin]; aOut = [eOut, eOut]; aIn = [eIn, eIn];
    }} else {{
      aLin = [eLin]; aOut = [eOut]; aIn = [eIn];
    }}
    var k1 = prop.numKeys - 1;
    var k2 = prop.numKeys;
    prop.setInterpolationTypeAtKey(k1, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
    prop.setInterpolationTypeAtKey(k2, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
    prop.setTemporalEaseAtKey(k1, aLin, aOut);
    prop.setTemporalEaseAtKey(k2, aIn, aLin);
  }}

  function zeroShape(sh) {{
    var tr = sh.property("ADBE Transform Group");
    tr.property("ADBE Anchor Point").setValue([0, 0]);
    tr.property("ADBE Position").setValue([0, 0]);
  }}

  function makeMatte(comp, name, left, top, width, height) {{
    var m = comp.layers.addShape();
    m.name = name;
    zeroShape(m);
    var grp = m.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
    var vecs = grp.property("ADBE Vectors Group");
    var rc = vecs.addProperty("ADBE Vector Shape - Rect");
    rc.property("ADBE Vector Rect Size").setValue([width, height]);
    rc.property("ADBE Vector Rect Position").setValue([left + width / 2, top + height / 2]);
    var fl = vecs.addProperty("ADBE Vector Graphic - Fill");
    fl.property("ADBE Vector Fill Color").setValue([1, 1, 1]);
    return m;
  }}

  var DETECTED_FONTS = null;
  function resolveFont(comp, weight) {{
    if (!DETECTED_FONTS) {{
      DETECTED_FONTS = {{ heavy: "Arial-BoldMT", bold: "Arial-BoldMT", light: "ArialMT" }};
      var candidatesHeavy = ["SFUIDisplay-Black", "Montserrat-ExtraBold", "Montserrat-Bold", "Inter-Black", "Arial-BoldMT"];
      var candidatesBold  = ["SFUIDisplay-Bold", "Montserrat-Bold", "Inter-Bold", "Arial-BoldMT"];
      var candidatesLight = ["SFUIDisplay-Light", "Montserrat-Regular", "Inter-Regular", "ArialMT"];
      var probe = comp.layers.addText("A");
      var sp = probe.property("ADBE Text Properties").property("ADBE Text Document");
      var i, td;
      for (i = 0; i < candidatesHeavy.length; i++) {{
        try {{ td = sp.value; td.font = candidatesHeavy[i]; sp.setValue(td); if (sp.value.font === candidatesHeavy[i]) {{ DETECTED_FONTS.heavy = candidatesHeavy[i]; break; }} }} catch (e) {{}}
      }}
      for (i = 0; i < candidatesBold.length; i++) {{
        try {{ td = sp.value; td.font = candidatesBold[i]; sp.setValue(td); if (sp.value.font === candidatesBold[i]) {{ DETECTED_FONTS.bold = candidatesBold[i]; break; }} }} catch (e) {{}}
      }}
      for (i = 0; i < candidatesLight.length; i++) {{
        try {{ td = sp.value; td.font = candidatesLight[i]; sp.setValue(td); if (sp.value.font === candidatesLight[i]) {{ DETECTED_FONTS.light = candidatesLight[i]; break; }} }} catch (e) {{}}
      }}
      probe.remove();
    }}
    return DETECTED_FONTS[weight] || DETECTED_FONTS.bold;
  }}

  function addStyledText(comp, name, textStr, weight, sizePx, colorArr, trackingVal, justifyVal, posX, posY) {{
    var lyr = comp.layers.addText(textStr);
    lyr.name = name;
    var sp = lyr.property("ADBE Text Properties").property("ADBE Text Document");
    var td = sp.value;
    td.resetCharStyle();
    td.resetParagraphStyle();
    td.text = textStr;
    td.font = resolveFont(comp, weight);
    td.fontSize = sizePx;
    td.applyFill = true;
    td.fillColor = colorArr;
    td.applyStroke = false;
    td.tracking = trackingVal;
    td.justification = justifyVal;
    sp.setValue(td);
    lyr.property("ADBE Transform Group").property("ADBE Position").setValue([posX, posY]);
    return lyr;
  }}

  function addLineShape(comp, name, vertices, closed, colorArr, strokeW, opacityVal, startT, endT, dashVal) {{
    var sh = comp.layers.addShape();
    sh.name = name;
    zeroShape(sh);
    var grp = sh.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
    var vecs = grp.property("ADBE Vectors Group");
    var pg = vecs.addProperty("ADBE Vector Shape - Group");
    var sObj = new Shape();
    sObj.vertices = vertices;
    sObj.closed = closed;
    pg.property("ADBE Vector Shape").setValue(sObj);
    var st = vecs.addProperty("ADBE Vector Graphic - Stroke");
    st.property("ADBE Vector Stroke Color").setValue(colorArr);
    st.property("ADBE Vector Stroke Width").setValue(strokeW);
    st.property("ADBE Vector Stroke Opacity").setValue(opacityVal);
    st.property("ADBE Vector Stroke Line Cap").setValue(2);
    st.property("ADBE Vector Stroke Line Join").setValue(2);
    if (dashVal && dashVal > 0) {{
      var dashes = st.property("ADBE Vector Stroke Dashes");
      var d1 = dashes.addProperty("ADBE Vector Stroke Dash 1");
      d1.setValue(dashVal);
      var g1 = dashes.addProperty("ADBE Vector Stroke Gap 1");
      g1.setValue(Math.round(dashVal * 0.75));
    }}
    var trm = vecs.addProperty("ADBE Vector Filter - Trim");
    var te = trm.property("ADBE Vector Trim End");
    te.setValueAtTime(startT, 0);
    te.setValueAtTime(endT, 100);
    setEase(te, 48, 88);
    return sh;
  }}

  function buildLotBoundary(comp, pal, f, t0) {{
    var pts = CFG.points;
    var cx = 0, cy = 0, minY = 99999;
    for (var i = 0; i < pts.length; i++) {{
      cx += pts[i][0];
      cy += pts[i][1];
      if (pts[i][1] < minY) minY = pts[i][1];
    }}
    cx = Math.round(cx / pts.length);
    cy = Math.round(cy / pts.length);

    var lotNull = comp.layers.addNull();
    lotNull.name = "RE_Lot_Master_Rig";
    lotNull.label = 11;
    lotNull.property("ADBE Transform Group").property("ADBE Position").setValue([cx, cy]);
    var created = [];

    // 1. Subtle 9% translucent parcel ground fill
    var fillSh = comp.layers.addShape();
    fillSh.name = "Lot_Parcel_Surface_Tint";
    zeroShape(fillSh);
    var fGrp = fillSh.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
    var fVecs = fGrp.property("ADBE Vectors Group");
    var fPg = fVecs.addProperty("ADBE Vector Shape - Group");
    var poly = new Shape();
    poly.vertices = pts;
    poly.closed = true;
    fPg.property("ADBE Vector Shape").setValue(poly);
    var fl = fVecs.addProperty("ADBE Vector Graphic - Fill");
    fl.property("ADBE Vector Fill Color").setValue(pal.accent);
    var fOp = fillSh.property("ADBE Transform Group").property("ADBE Opacity");
    fOp.setValueAtTime(t0 + 4 * f, 0);
    fOp.setValueAtTime(t0 + 20 * f, 9);
    created.push(fillSh);

    // 2. Dashed cadastre guide + solid brushed-brass perimeter
    var dashGuide = addLineShape(comp, "Lot_Cadastre_Dash", pts, true, pal.muted, 1.5, 28, t0 + 1 * f, t0 + 18 * f, 14);
    var mainPerim = addLineShape(comp, "Lot_Boundary_Beam", pts, true, pal.accent, 3.5, 100, t0 + 4 * f, t0 + 28 * f, 0);
    mainPerim.label = 11;
    created.push(dashGuide, mainPerim);

    // 3. Corner survey crosshair ticks at each polygon vertex
    var e75 = new KeyframeEase(0, 75);
    var e85 = new KeyframeEase(0, 85);
    for (var vi = 0; vi < pts.length; vi++) {{
      var vx = pts[vi][0], vy = pts[vi][1];
      var cTick = comp.layers.addShape();
      cTick.name = "Lot_Corner_Tick_" + (vi + 1);
      var ctTr = cTick.property("ADBE Transform Group");
      ctTr.property("ADBE Anchor Point").setValue([0, 0]);
      ctTr.property("ADBE Position").setValue([vx, vy]);
      var cg = cTick.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
      var cv = cg.property("ADBE Vectors Group");
      var cel = cv.addProperty("ADBE Vector Shape - Ellipse");
      cel.property("ADBE Vector Ellipse Size").setValue([14, 14]);
      var cst = cv.addProperty("ADBE Vector Graphic - Stroke");
      cst.property("ADBE Vector Stroke Color").setValue(pal.accent);
      cst.property("ADBE Vector Stroke Width").setValue(2.2);
      var cfl = cv.addProperty("ADBE Vector Graphic - Fill");
      cfl.property("ADBE Vector Fill Color").setValue(pal.bg);
      var sc = ctTr.property("ADBE Scale");
      var kt = t0 + (4 + vi * 4) * f;
      sc.setValueAtTime(kt, [0, 0, 100]);
      sc.setValueAtTime(kt + 5 * f, [116, 116, 100]);
      sc.setValueAtTime(kt + 10 * f, [100, 100, 100]);
      sc.setTemporalEaseAtKey(2, [e75, e75, e75], [e75, e75, e75]);
      sc.setTemporalEaseAtKey(3, [e85, e85, e85], [e75, e75, e75]);
      created.push(cTick);
    }}

    // 4. Vertical architectural leader stem + Area & Subtitle readout
    var stemTopY = Math.max(180, minY - 115);
    var stemVerts = [[cx, cy], [cx, stemTopY], [cx + 34, stemTopY - 26], [cx + 210, stemTopY - 26]];
    var stem = addLineShape(comp, "Lot_Area_Leader_Stem", stemVerts, false, pal.accent, 2.2, 95, t0 + 14 * f, t0 + 30 * f, 0);
    created.push(stem);

    var areaTxt = addStyledText(comp, "Lot_Area_Hero", CFG.area, "heavy", 52, pal.text_main, -10, ParagraphJustification.LEFT_JUSTIFY, cx + 42, stemTopY - 42);
    var aRect = areaTxt.sourceRectAtTime(t0 + 2.0, false);
    var aMatte = makeMatte(comp, "Matte_Lot_Area", cx + 42 + aRect.left - 8, (stemTopY - 42) + aRect.top - 8, aRect.width + 24, aRect.height + 18);
    areaTxt.moveAfter(aMatte);
    areaTxt.setTrackMatte(aMatte, TrackMatteType.ALPHA);
    var aPos = areaTxt.property("ADBE Transform Group").property("ADBE Position");
    aPos.setValueAtTime(t0 + 18 * f, [cx + 42, (stemTopY - 42) + aRect.height + 22]);
    aPos.setValueAtTime(t0 + 34 * f, [cx + 42, stemTopY - 42]);
    setEase(aPos, 28, 88);
    areaTxt.motionBlur = true;
    created.push(aMatte, areaTxt);

    if (CFG.subtitle && CFG.subtitle.length > 0) {{
      var subY = stemTopY + 4;
      var subTxt = addStyledText(comp, "Lot_Area_Subtitle", CFG.subtitle, "bold", 20, pal.accent, 110, ParagraphJustification.LEFT_JUSTIFY, cx + 44, subY);
      var sRect = subTxt.sourceRectAtTime(t0 + 2.0, false);
      var sMatte = makeMatte(comp, "Matte_Lot_Sub", cx + 44 + sRect.left - 8, subY + sRect.top - 8, sRect.width + 24, sRect.height + 16);
      subTxt.moveAfter(sMatte);
      subTxt.setTrackMatte(sMatte, TrackMatteType.ALPHA);
      var sPos = subTxt.property("ADBE Transform Group").property("ADBE Position");
      sPos.setValueAtTime(t0 + 22 * f, [cx + 44, subY + sRect.height + 18]);
      sPos.setValueAtTime(t0 + 36 * f, [cx + 44, subY]);
      setEase(sPos, 28, 86);
      subTxt.motionBlur = true;
      created.push(sMatte, subTxt);
    }}

    for (var ci = 0; ci < created.length; ci++) {{
      created[ci].parent = lotNull;
    }}
    if (CFG.attach_track_null) {{
      var tn = comp.layer(CFG.attach_track_null);
      if (tn) {{
        if (tn.threeDLayer) {{
          lotNull.threeDLayer = true;
          for (var ti = 0; ti < created.length; ti++) created[ti].threeDLayer = true;
        }}
        lotNull.parent = tn;
      }}
    }}
    lotNull.moveToBeginning();
    return created.length + 1;
  }}

  function buildPoiPins(comp, pal, f, t0) {{
    var pins = CFG.pins || [];
    var count = 0;
    for (var pi = 0; pi < pins.length; pi++) {{
      var p = pins[pi];
      var px = p.x, py = p.y;
      var stOff = pi * 5 * f;
      var pNull = comp.layers.addNull();
      pNull.name = "POI_Anchor_" + (pi + 1);
      pNull.label = 9;
      pNull.property("ADBE Transform Group").property("ADBE Position").setValue([px, py]);
      var kids = [];

      var ring = comp.layers.addShape();
      ring.name = "POI_Ground_Dot_" + (pi + 1);
      var rTr = ring.property("ADBE Transform Group");
      rTr.property("ADBE Anchor Point").setValue([0, 0]);
      rTr.property("ADBE Position").setValue([px, py]);
      var rg = ring.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
      var rv = rg.property("ADBE Vectors Group");
      var rel = rv.addProperty("ADBE Vector Shape - Ellipse");
      rel.property("ADBE Vector Ellipse Size").setValue([12, 12]);
      var rfl = rv.addProperty("ADBE Vector Graphic - Fill");
      rfl.property("ADBE Vector Fill Color").setValue(pal.accent);
      var rSc = rTr.property("ADBE Transform Group").property("ADBE Scale") || rTr.property("ADBE Scale");
      rSc.setValueAtTime(t0 + stOff + 6 * f, [0, 0, 100]);
      rSc.setValueAtTime(t0 + stOff + 14 * f, [100, 100, 100]);
      setEase(rSc, 25, 85);
      kids.push(ring);

      var dir = (px > comp.width * 0.58) ? -1 : 1;
      var shelfEnd = px + dir * 185;
      var topY = py - 92;
      var stemV = [[px, py], [px, topY], [px + dir * 22, topY - 18], [shelfEnd, topY - 18]];
      var pStem = addLineShape(comp, "POI_Stem_" + (pi + 1), stemV, false, pal.accent, 2.0, 95, t0 + stOff + 8 * f, t0 + stOff + 24 * f, 0);
      kids.push(pStem);

      var just = (dir > 0) ? ParagraphJustification.LEFT_JUSTIFY : ParagraphJustification.RIGHT_JUSTIFY;
      var txtX = px + dir * 28;
      var lbl = addStyledText(comp, "POI_Label_" + (pi + 1), p.label, "bold", 22, pal.text_main, 70, just, txtX, topY - 30);
      var lRect = lbl.sourceRectAtTime(t0 + 2.0, false);
      var mLeft = txtX + lRect.left - 6;
      var lMatte = makeMatte(comp, "Matte_POI_" + (pi + 1), mLeft, (topY - 30) + lRect.top - 6, lRect.width + 16, lRect.height + 14);
      lbl.moveAfter(lMatte);
      lbl.setTrackMatte(lMatte, TrackMatteType.ALPHA);
      var lPos = lbl.property("ADBE Transform Group").property("ADBE Position");
      lPos.setValueAtTime(t0 + stOff + 14 * f, [txtX, (topY - 30) + lRect.height + 16]);
      lPos.setValueAtTime(t0 + stOff + 28 * f, [txtX, topY - 30]);
      setEase(lPos, 28, 86);
      lbl.motionBlur = true;
      kids.push(lMatte, lbl);

      if (p.dist && p.dist.length > 0) {{
        var dLbl = addStyledText(comp, "POI_Dist_" + (pi + 1), p.dist, "heavy", 19, pal.accent, 110, just, txtX, topY + 6);
        var dOp = dLbl.property("ADBE Transform Group").property("ADBE Opacity");
        dOp.setValueAtTime(t0 + stOff + 18 * f, 0);
        dOp.setValueAtTime(t0 + stOff + 28 * f, 100);
        kids.push(dLbl);
      }}

      for (var ki = 0; ki < kids.length; ki++) kids[ki].parent = pNull;
      pNull.moveToBeginning();
      count += kids.length + 1;
    }}
    return count;
  }}

  function buildSpecCard(comp, pal, f, t0) {{
    var specs = CFG.specs || [];
    if (specs.length === 0) return 0;
    var isPortrait = comp.height >= comp.width;
    var marginX = isPortrait ? 110 : 180;
    var leftX = marginX;
    var rightX = comp.width - marginX;
    var totalW = rightX - leftX;
    var baseTopY = isPortrait ? Math.round(comp.height * 0.72) : Math.round(comp.height * 0.73);
    var rowH = isPortrait ? 118 : 96;
    var baseBotY = baseTopY + rowH;

    var specNull = comp.layers.addNull();
    specNull.name = "RE_Spec_Master_Rig";
    specNull.label = 10;
    specNull.property("ADBE Transform Group").property("ADBE Position").setValue([comp.width / 2, baseTopY + rowH / 2]);
    var kids = [];

    // Top & bottom architectural hairline rules
    var topRule = addLineShape(comp, "Spec_Rule_Top", [[leftX, baseTopY], [rightX, baseTopY]], false, pal.accent, 2.2, 95, t0 + 6 * f, t0 + 24 * f, 0);
    var botRule = addLineShape(comp, "Spec_Rule_Bottom", [[leftX, baseBotY], [rightX, baseBotY]], false, pal.muted, 1.5, 55, t0 + 10 * f, t0 + 28 * f, 0);
    kids.push(topRule, botRule);

    // Optional Property Title Eyebrow above top rule
    if (CFG.title && CFG.title.length > 0) {{
      var tY = baseTopY - 22;
      var tLyr = addStyledText(comp, "Spec_Title_Eyebrow", CFG.title, "bold", isPortrait ? 22 : 20, pal.accent, 130, ParagraphJustification.LEFT_JUSTIFY, leftX, tY);
      var tRect = tLyr.sourceRectAtTime(t0 + 2.0, false);
      var tMatte = makeMatte(comp, "Matte_Spec_Title", leftX + tRect.left - 6, tY + tRect.top - 6, tRect.width + 18, tRect.height + 14);
      tLyr.moveAfter(tMatte);
      tLyr.setTrackMatte(tMatte, TrackMatteType.ALPHA);
      var tPos = tLyr.property("ADBE Transform Group").property("ADBE Position");
      tPos.setValueAtTime(t0 + 8 * f, [leftX, tY + tRect.height + 16]);
      tPos.setValueAtTime(t0 + 22 * f, [leftX, tY]);
      setEase(tPos, 28, 86);
      tLyr.motionBlur = true;
      kids.push(tMatte, tLyr);
    }}

    // Columns & Vertical Dividers
    var colW = totalW / specs.length;
    for (var si = 0; si < specs.length; si++) {{
      var stDelay = si * 3 * f;
      if (si > 0) {{
        var divX = Math.round(leftX + si * colW);
        var vDiv = addLineShape(comp, "Spec_Divider_" + si, [[divX, baseTopY + 18], [divX, baseBotY - 18]], false, pal.muted, 1.5, 45, t0 + 12 * f + stDelay, t0 + 24 * f + stDelay, 0);
        kids.push(vDiv);
      }}
      var colCenterX = Math.round(leftX + (si + 0.5) * colW);
      var valY = baseTopY + (isPortrait ? 62 : 52);
      var lblY = baseTopY + (isPortrait ? 96 : 80);

      var valSize = (specs.length >= 4 && isPortrait) ? 38 : 46;
      var vLyr = addStyledText(comp, "Spec_Val_" + (si + 1), specs[si].value, "heavy", valSize, pal.text_main, -10, ParagraphJustification.CENTER_JUSTIFY, colCenterX, valY);
      var vRect = vLyr.sourceRectAtTime(t0 + 2.0, false);
      var vMatte = makeMatte(comp, "Matte_Spec_Val_" + (si + 1), colCenterX + vRect.left - 8, valY + vRect.top - 8, vRect.width + 18, vRect.height + 16);
      vLyr.moveAfter(vMatte);
      vLyr.setTrackMatte(vMatte, TrackMatteType.ALPHA);
      var vPos = vLyr.property("ADBE Transform Group").property("ADBE Position");
      vPos.setValueAtTime(t0 + 12 * f + stDelay, [colCenterX, valY + vRect.height + 20]);
      vPos.setValueAtTime(t0 + 28 * f + stDelay, [colCenterX, valY]);
      setEase(vPos, 28, 88);
      vLyr.motionBlur = true;
      kids.push(vMatte, vLyr);

      if (specs[si].label && specs[si].label.length > 0) {{
        var lLyr = addStyledText(comp, "Spec_Lbl_" + (si + 1), specs[si].label, "light", isPortrait ? 18 : 16, pal.text_sub, 120, ParagraphJustification.CENTER_JUSTIFY, colCenterX, lblY);
        var lOp = lLyr.property("ADBE Transform Group").property("ADBE Opacity");
        lOp.setValueAtTime(t0 + 16 * f + stDelay, 0);
        lOp.setValueAtTime(t0 + 28 * f + stDelay, 88);
        kids.push(lLyr);
      }}
    }}

    // Optional Price / Private Tour Footer below bottom rule
    if (CFG.price && CFG.price.length > 0) {{
      var pY = baseBotY + (isPortrait ? 44 : 36);
      var pLyr = addStyledText(comp, "Spec_Price_CTA", CFG.price, "bold", isPortrait ? 26 : 22, pal.text_main, 90, ParagraphJustification.CENTER_JUSTIFY, comp.width / 2, pY);
      var pRect = pLyr.sourceRectAtTime(t0 + 2.0, false);
      var pMatte = makeMatte(comp, "Matte_Spec_Price", (comp.width / 2) + pRect.left - 8, pY + pRect.top - 8, pRect.width + 20, pRect.height + 16);
      pLyr.moveAfter(pMatte);
      pLyr.setTrackMatte(pMatte, TrackMatteType.ALPHA);
      var pPos = pLyr.property("ADBE Transform Group").property("ADBE Position");
      pPos.setValueAtTime(t0 + 20 * f, [comp.width / 2, pY + pRect.height + 18]);
      pPos.setValueAtTime(t0 + 36 * f, [comp.width / 2, pY]);
      setEase(pPos, 28, 88);
      pLyr.motionBlur = true;
      kids.push(pMatte, pLyr);
    }}

    for (var ki = 0; ki < kids.length; ki++) kids[ki].parent = specNull;
    specNull.moveToBeginning();
    return kids.length + 1;
  }}

  app.beginUndoGroup("Real Estate AE Callouts (" + CFG.mode + ")");
  try {{
    var proj = app.project;
    var pal = CFG.palette_colors;
    var comp = null;

    if (CFG.target_comp) {{
      for (var i = 1; i <= proj.numItems; i++) {{
        var it = proj.item(i);
        if ((it instanceof CompItem) && it.name === CFG.target_comp) {{
          comp = it;
          break;
        }}
      }}
    }}

    var createdNewComp = false;
    if (!comp) {{
      var folderName = "_Real_Estate_AE_Callouts";
      var demoFolder = null;
      for (var fi = 1; fi <= proj.numItems; fi++) {{
        var fit = proj.item(fi);
        if ((fit instanceof FolderItem) && fit.name === folderName) {{
          demoFolder = fit;
          break;
        }}
      }}
      if (!demoFolder) demoFolder = proj.items.addFolder(folderName);

      var newName = CFG.new_comp || ("RE_" + CFG.mode.replace("-", "_") + "_Demo");
      for (var ci = proj.numItems; ci >= 1; ci--) {{
        var cit = proj.item(ci);
        if ((cit instanceof CompItem) && cit.name === newName && cit.parentFolder === demoFolder) {{
          cit.remove();
        }}
      }}
      comp = proj.items.addComp(newName, CFG.comp_w, CFG.comp_h, 1.0, CFG.duration, CFG.fps);
      comp.parentFolder = demoFolder;
      comp.bgColor = pal.bg;
      comp.motionBlur = true;
      comp.shutterAngle = 180;
      comp.workAreaStart = 0;
      comp.workAreaDuration = Math.min(CFG.duration, 4.5);
      createdNewComp = true;

      // Subtle architectural dusk slate ground for standalone preview (locked so easy to hide/copy)
      var bg = comp.layers.addSolid(pal.bg, "BG_Architectural_Slate_Guide", CFG.comp_w, CFG.comp_h, 1.0);
      bg.guideLayer = true;
      var rmp = bg.property("ADBE Effect Parade").addProperty("ADBE Ramp");
      rmp.property("ADBE Ramp-0001").setValue([CFG.comp_w / 2, CFG.comp_h * 0.48]);
      rmp.property("ADBE Ramp-0002").setValue([0.10, 0.095, 0.082, 1]);
      rmp.property("ADBE Ramp-0003").setValue([CFG.comp_w / 2, CFG.comp_h * 0.96]);
      rmp.property("ADBE Ramp-0004").setValue([0.032, 0.035, 0.042, 1]);
      rmp.property("ADBE Ramp-0005").setValue(2);
      bg.locked = true;
    }} else {{
      comp.motionBlur = true;
      comp.shutterAngle = 180;
    }}

    var f = 1.0 / comp.frameRate;
    var t0 = CFG.start_sec || 0.0;
    var builtLayers = 0;

    if (CFG.mode === "lot-boundary") {{
      builtLayers += buildLotBoundary(comp, pal, f, t0);
    }} else if (CFG.mode === "spec-card") {{
      builtLayers += buildSpecCard(comp, pal, f, t0);
    }} else if (CFG.mode === "poi-pin") {{
      builtLayers += buildPoiPins(comp, pal, f, t0);
    }} else if (CFG.mode === "combo-showcase") {{
      builtLayers += buildLotBoundary(comp, pal, f, t0);
      builtLayers += buildPoiPins(comp, pal, f, t0 + 6 * f);
      builtLayers += buildSpecCard(comp, pal, f, t0 + 10 * f);
    }}

    comp.time = Math.min(comp.duration - f, t0 + 2.2);
    comp.openInViewer();
    if (proj.file && !CFG.skip_save) {{
      proj.save(proj.file);
    }}

    return JSON.stringify({{
      ok: true,
      mode: CFG.mode,
      compName: comp.name,
      createdNewComp: createdNewComp,
      layersBuilt: builtLayers,
      totalCompLayers: comp.numLayers,
      fontsUsed: DETECTED_FONTS,
      savedFile: (proj.file && !CFG.skip_save) ? proj.file.fsName : null
    }});
  }} catch (err) {{
    return JSON.stringify({{ ok: false, error: err.toString(), line: err.line }});
  }} finally {{
    app.endUndoGroup();
  }}
}})()
"""


def execute_in_live_ae(jsx_code: str, timeout_sec: float = 12.0) -> dict[str, Any]:
    temp_root = Path(tempfile.gettempdir())
    cid = uuid.uuid4().hex[:10]
    jsx_file = temp_root / f"re_ae_callouts_{cid}.jsx"
    jsx_file.write_text(jsx_code, encoding="utf-8")
    jsx_posix = str(jsx_file).replace("\\", "/")

    # Tier 1: Primary <200ms Live CEP Bridge
    bridge_dir = temp_root / "after-effects-mcp-bridge"
    hb_file = bridge_dir / "bridge-heartbeat.json"
    if hb_file.is_file():
        try:
            hb = json.loads(hb_file.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            hb = {}
        if hb.get("state") == "running":
            t0 = time.perf_counter()
            cmd_tmp = bridge_dir / f"cmd_{cid}.tmp"
            cmd_jsx = bridge_dir / f"cmd_{cid}.jsx"
            res_json = bridge_dir / f"res_{cid}.json"
            expr = f'(function(){{ try {{ return $.evalFile("{jsx_posix}"); }} catch(e) {{ return JSON.stringify({{ok:false,error:e.toString()}}); }} }})()'
            cmd_tmp.write_text(expr, encoding="utf-8")
            os.replace(cmd_tmp, cmd_jsx)
            deadline = time.perf_counter() + timeout_sec
            while time.perf_counter() < deadline:
                if res_json.is_file() and res_json.stat().st_size > 0:
                    raw = res_json.read_text(encoding="utf-8", errors="replace").strip()
                    jsx_file.unlink(missing_ok=True)
                    try:
                        outer = json.loads(raw)
                        if isinstance(outer, dict) and "result" in outer and isinstance(outer["result"], str):
                            inner = json.loads(outer["result"])
                            inner["bridge"] = "cep-live-tier1"
                            inner["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 1)
                            return inner
                        if isinstance(outer, dict):
                            outer["bridge"] = "cep-live-tier1"
                            outer["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 1)
                            return outer
                    except json.JSONDecodeError:
                        return {"ok": True, "raw": raw, "bridge": "cep-live-tier1"}
                time.sleep(0.03)

    # Tier 2 Fallback: adobe_turbo.py ae-jsx (AfterFX.exe -r)
    turbo_script = Path.home() / ".gemini" / "config" / "skills" / "adobe-mcp-turbo" / "scripts" / "adobe_turbo.py"
    if turbo_script.is_file():
        proc = subprocess.run(
            [sys.executable, str(turbo_script), "ae-jsx", "--no-undo", "--file", str(jsx_file)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        jsx_file.unlink(missing_ok=True)
        try:
            return json.loads(proc.stdout)
        except Exception:
            return {"ok": False, "error": proc.stdout or proc.stderr}

    return {
        "ok": False,
        "error": "Neither Live CEP Bridge (%TEMP%/after-effects-mcp-bridge) nor adobe_turbo.py was available.",
        "saved_jsx": str(jsx_file),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Real Estate After Effects Callouts & Lot Boundary Builder")
    parser.add_argument("mode", choices=["lot-boundary", "spec-card", "poi-pin", "combo-showcase"])
    parser.add_argument("--target-comp", default="", help="Existing After Effects composition name to add layers into")
    parser.add_argument("--new-comp", default="", help="Name of standalone composition to create when --target-comp is omitted")
    parser.add_argument("--aspect", choices=["9:16", "16:9"], default="9:16", help="Aspect ratio when creating a new composition")
    parser.add_argument("--fps", type=float, default=24.0)
    parser.add_argument("--duration", type=float, default=5.0)
    parser.add_argument("--start-sec", type=float, default=0.0)
    parser.add_argument("--palette", choices=list(PALETTES.keys()), default="brass")
    parser.add_argument("--area", default="1,250 M²", help="Primary lot surface readout")
    parser.add_argument("--subtitle", default="TERRAIN TITRÉ · FAÇADE 28M", help="Secondary parcel subtitle")
    parser.add_argument("--points", default="", help="Semicolon-separated x,y polygon vertices (e.g. '250,790;830,745;915,1120;185,1165')")
    parser.add_argument("--attach-track-null", default="", help="Optional 3D Camera Tracker Null layer name to parent lot rig onto")
    parser.add_argument("--title", default="VILLA CONTEMPORAINE · ANFA", help="Eyebrow property title above spec grid")
    parser.add_argument("--specs", default="5|CHAMBRES;4|SDB;620 M²|CONSTRUIT;1,100 M²|TERRAIN", help="Semicolon-separated VALUE|LABEL pairs")
    parser.add_argument("--price", default="14 500 000 MAD · VISITE PRIVÉE", help="Optional closing price / CTA footer")
    parser.add_argument("--pins", default="780,520|PLAGE PRIVÉE|03 MIN;290,600|ÉCOLE INTERNATIONALE|800 M", help="Semicolon-separated x,y|LABEL|DISTANCE pins")
    parser.add_argument("--skip-save", action="store_true", help="Do not call app.project.save() after building")
    parser.add_argument("--dry-run-jsx", default="", help="Write generated ES3 .jsx to this path without executing in After Effects")

    args = parser.parse_args()
    comp_w, comp_h = (1080, 1920) if args.aspect == "9:16" else (1920, 1080)

    cfg = {
        "mode": args.mode,
        "target_comp": args.target_comp,
        "new_comp": args.new_comp,
        "comp_w": comp_w,
        "comp_h": comp_h,
        "fps": args.fps,
        "duration": args.duration,
        "start_sec": args.start_sec,
        "palette": args.palette,
        "palette_colors": PALETTES[args.palette],
        "area": args.area,
        "subtitle": args.subtitle,
        "points": parse_points(args.points, comp_w, comp_h),
        "attach_track_null": args.attach_track_null,
        "title": args.title,
        "specs": parse_specs(args.specs),
        "price": args.price,
        "pins": parse_pins(args.pins),
        "skip_save": args.skip_save,
    }

    jsx_code = generate_jsx(cfg)
    if args.dry_run_jsx:
        out_p = Path(args.dry_run_jsx).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(jsx_code, encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        print(json.dumps({"ok": True, "dry_run_jsx": str(out_p), "bytes": len(jsx_code)}, ensure_ascii=False, indent=2))
        return

    res = execute_in_live_ae(jsx_code)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res.get("ok") else 1)


if __name__ == "__main__":
    main()
