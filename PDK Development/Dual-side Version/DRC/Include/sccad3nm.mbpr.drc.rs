rMBPR_1 @= { @ "BRP.1 : MBPR vertical width >= 25 nm";
	internal1(aMBPR, < 0.025, extension = NONE, direction = VERTICAL);
}

rMBPR_2 @= { @ "MBPR.2 : Minimum vertical spacing between MBPR shapes >= 12.5 nm";
	external1(aMBPR, < 0.0125, extension = NONE, direction = VERTICAL); 

}

rMBPR_3 @= { @ "MBPR.3 : MBPR must be continuous";
	external1(aMBPR, < 10, direction = HORIZONTAL, extension = NONE);
}

rMBPR_4 @= { @ "MBPR.4 : MBPR may not bend";
	not_rectangles(aMBPR);
}

