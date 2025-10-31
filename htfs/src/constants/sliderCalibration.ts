// Auto-generated slider calibration data
// Generated from model predictions - DO NOT EDIT MANUALLY

export const SLIDER_CALIBRATION = {
  "0": {
    "expected_default_prob": 0.105236370763096,
    "expected_default_pct": 10.5236370763096,
    "expected_decision": "APPROVED",
    "expected_risk_category": "LOW_RISK"
  },
  "5": {
    "expected_default_prob": 0.105236370763096,
    "expected_default_pct": 10.5236370763096,
    "expected_decision": "APPROVED",
    "expected_risk_category": "LOW_RISK"
  },
  "10": {
    "expected_default_prob": 0.14281854606291688,
    "expected_default_pct": 14.281854606291688,
    "expected_decision": "APPROVED",
    "expected_risk_category": "LOW_RISK"
  },
  "15": {
    "expected_default_prob": 0.14281854606291688,
    "expected_default_pct": 14.281854606291688,
    "expected_decision": "APPROVED",
    "expected_risk_category": "LOW_RISK"
  },
  "21": {
    "expected_default_prob": 0.1451232298162164,
    "expected_default_pct": 14.51232298162164,
    "expected_decision": "APPROVED",
    "expected_risk_category": "LOW_RISK"
  },
  "26": {
    "expected_default_prob": 0.16463160367325447,
    "expected_default_pct": 16.463160367325447,
    "expected_decision": "APPROVED",
    "expected_risk_category": "LOW_RISK"
  },
  "31": {
    "expected_default_prob": 0.1721720545547465,
    "expected_default_pct": 17.217205455474648,
    "expected_decision": "APPROVED",
    "expected_risk_category": "LOW_RISK"
  },
  "36": {
    "expected_default_prob": 0.1721720545547465,
    "expected_default_pct": 17.217205455474648,
    "expected_decision": "APPROVED",
    "expected_risk_category": "LOW_RISK"
  },
  "42": {
    "expected_default_prob": 0.28053445332606686,
    "expected_default_pct": 28.053445332606685,
    "expected_decision": "MANUAL_REVIEW",
    "expected_risk_category": "MEDIUM_RISK"
  },
  "47": {
    "expected_default_prob": 0.2809646926301357,
    "expected_default_pct": 28.096469263013567,
    "expected_decision": "MANUAL_REVIEW",
    "expected_risk_category": "MEDIUM_RISK"
  },
  "52": {
    "expected_default_prob": 0.28266298284134184,
    "expected_default_pct": 28.266298284134184,
    "expected_decision": "MANUAL_REVIEW",
    "expected_risk_category": "MEDIUM_RISK"
  },
  "57": {
    "expected_default_prob": 0.33549698883988077,
    "expected_default_pct": 33.54969888398808,
    "expected_decision": "MANUAL_REVIEW",
    "expected_risk_category": "MEDIUM_RISK"
  },
  "63": {
    "expected_default_prob": 0.34867800352624045,
    "expected_default_pct": 34.867800352624045,
    "expected_decision": "MANUAL_REVIEW",
    "expected_risk_category": "MEDIUM_RISK"
  },
  "68": {
    "expected_default_prob": 0.40251712777565574,
    "expected_default_pct": 40.25171277756557,
    "expected_decision": "MANUAL_REVIEW",
    "expected_risk_category": "MEDIUM_RISK"
  },
  "73": {
    "expected_default_prob": 0.6502216176340112,
    "expected_default_pct": 65.02216176340112,
    "expected_decision": "DENIED",
    "expected_risk_category": "HIGH_RISK"
  },
  "78": {
    "expected_default_prob": 0.6627920504143944,
    "expected_default_pct": 66.27920504143944,
    "expected_decision": "DENIED",
    "expected_risk_category": "HIGH_RISK"
  },
  "84": {
    "expected_default_prob": 0.6633885739849306,
    "expected_default_pct": 66.33885739849306,
    "expected_decision": "DENIED",
    "expected_risk_category": "HIGH_RISK"
  },
  "89": {
    "expected_default_prob": 0.7168123424520485,
    "expected_default_pct": 71.68123424520485,
    "expected_decision": "DENIED",
    "expected_risk_category": "HIGH_RISK"
  },
  "94": {
    "expected_default_prob": 0.8367515651713935,
    "expected_default_pct": 83.67515651713934,
    "expected_decision": "DENIED",
    "expected_risk_category": "HIGH_RISK"
  },
  "100": {
    "expected_default_prob": 0.8378887957888979,
    "expected_default_pct": 83.78887957888979,
    "expected_decision": "DENIED",
    "expected_risk_category": "HIGH_RISK"
  }
};

export const getExpectedResult = (sliderRisk: number) => {
  // Find closest calibration point
  const calibrationPoints = Object.keys(SLIDER_CALIBRATION).map(Number).sort((a, b) => a - b);

  let closestPoint = calibrationPoints[0];
  let minDiff = Math.abs(sliderRisk - closestPoint);

  for (const point of calibrationPoints) {
    const diff = Math.abs(sliderRisk - point);
    if (diff < minDiff) {
      minDiff = diff;
      closestPoint = point;
    }
  }

  return SLIDER_CALIBRATION[closestPoint.toString() as keyof typeof SLIDER_CALIBRATION];
};
