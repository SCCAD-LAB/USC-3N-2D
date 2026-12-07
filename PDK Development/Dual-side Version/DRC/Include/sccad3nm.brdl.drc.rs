
// Backside RDL and pad rules (below MB2).
// The values are assumptions for a research kit.
// See PDK Development/Dual-side Version/BACKSIDE_RDL.md.
// VRDL: via MB2 -> BRDL. BRDL: backside RDL. BPAD: pad opening.

rVRDL_1 @= { @ "VRDL.W.1 : VRDL width >= 0.40 um";
        internal1( aVRDL, < 0.40, extension = NONE);
}

rVRDL_2 @= { @ "VRDL.W.2 : VRDL must be a 0.40 um x 0.40 um square";
        not_rectangles( aVRDL, sides = {0.40, 0.40});
}

rVRDL_3 @= { @ "VRDL.S.1 : VRDL spacing >= 0.40 um";
        external1( aVRDL, < 0.40, extension = RADIAL);
}

rVRDL_4 @= { @ "VRDL.EN.1 : VRDL must be fully covered by MB2";
        aVRDL not aMB2;
}

rVRDL_5 @= { @ "VRDL.EN.2 : VRDL enclosure by MB2 >= 0.04 um";
        enclose( aVRDL, aMB2, < 0.04, extension = NONE);
}

rVRDL_6 @= { @ "VRDL.EN.3 : VRDL must be fully covered by BRDL";
        aVRDL not aBRDL;
}

rVRDL_7 @= { @ "VRDL.EN.4 : VRDL enclosure by BRDL >= 0.50 um";
        enclose( aVRDL, aBRDL, < 0.50, extension = NONE);
}

rBRDL_1 @= { @ "BRDL.W.1 : BRDL width >= 2.0 um";
        internal1( aBRDL, < 2.0, extension = NONE);
}

rBRDL_2 @= { @ "BRDL.S.1 : BRDL spacing >= 2.0 um";
        external1( aBRDL, < 2.0, extension = RADIAL);
}

rBRDL_3 @= { @ "BRDL.A.1 : BRDL area >= 8.0 um2";
        area( aBRDL, < 8.0);
}

rBPAD_1 @= { @ "BPAD.W.1 : BPAD width >= 15.0 um";
        internal1( aBPAD, < 15.0, extension = NONE);
}

rBPAD_2 @= { @ "BPAD.S.1 : BPAD spacing >= 21.0 um (36 um pad pitch)";
        external1( aBPAD, < 21.0, extension = RADIAL);
}

rBPAD_3 @= { @ "BPAD.EN.1 : BPAD must be fully covered by BRDL";
        aBPAD not aBRDL;
}

rBPAD_4 @= { @ "BPAD.EN.2 : BPAD enclosure by BRDL >= 2.0 um";
        enclose( aBPAD, aBRDL, < 2.0, extension = NONE);
}
