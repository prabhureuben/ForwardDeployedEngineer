// ============================================================================
// main.ts - display and categorize every patient in patients.json
// ============================================================================
// Run it (from this folder):  node main.ts
// To add patients first:      node add-patients.ts
// ============================================================================

import { categorizePatients, displayPatients } from "./patient-functions.ts";
import { loadPatients } from "./patient-storage.ts";

const patients = loadPatients();

console.log("===== All patients =====");
displayPatients(patients);

console.log("\n===== Patients by medical history =====");
categorizePatients(patients);
