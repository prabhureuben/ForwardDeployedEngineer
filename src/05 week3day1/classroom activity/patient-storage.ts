// ============================================================================
// patient-storage.ts - load and save the patients in patients.json
// ============================================================================
// An array is lost when the program ends; a file is not. main.ts and
// add-patients.ts both use this file, so they share the same patients.
// ============================================================================

import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import type { Patient } from "./patient-interface.ts";

// import.meta.dirname is the folder THIS file is in, so patients.json is found
// no matter which folder you run the program from.
const FILE_PATH = join(import.meta.dirname, "patients.json");


export function loadPatients(): Patient[] {
    // No file yet: start with an empty list. savePatients() will create it.
    if (!existsSync(FILE_PATH)) {
        return [];
    }

    // JSON text -> array, like Python's json.loads(). TypeScript cannot check
    // what is inside a file; `: Patient[]` is our promise about its contents.
    const patients: Patient[] = JSON.parse(readFileSync(FILE_PATH, "utf-8"));

    // JSON has no Date type, so fromWhen comes back as text. Turn it back into
    // a real Date, or toISOString() in displayPatients would fail.
    for (const patient of patients) {
        const history = patient.medicalHistory;
        if (history.fromWhen !== null) {
            history.fromWhen = new Date(history.fromWhen);
        }
    }
    return patients;
}


export function savePatients(patients: Patient[]): void {
    // Array -> JSON text, like json.dumps(patients, indent=2).
    // Dates are written as text automatically. The whole file is replaced.
    writeFileSync(FILE_PATH, JSON.stringify(patients, null, 2) + "\n");
}
