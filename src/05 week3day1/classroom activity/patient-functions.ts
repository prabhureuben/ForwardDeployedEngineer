// ============================================================================
// patient-functions.ts - add, display and categorize patients (tasks 2, 3, 4)
// ============================================================================
// This file only DEFINES functions. Run main.ts to see them work.
// ============================================================================

import type { Patient } from "./patient-interface.ts";


// ---------------------------------------------------------------------------
// Task 2: add a new patient to an array of patients
// ---------------------------------------------------------------------------
// push() changes the caller's own array, so there is nothing to return (void).
// Python comparison: patients.append(patient)
export function addPatient(patients: Patient[], patient: Patient): void {
    patients.push(patient);
}


// ---------------------------------------------------------------------------
// Task 3: display the details of all patients
// ---------------------------------------------------------------------------
export function displayPatients(patients: Patient[]): void {
    // 3a) for...of visits each patient in turn, like Python's `for p in patients`
    for (const patient of patients) {
        const history = patient.medicalHistory;

        console.log(`Patient ID     : ${patient.patientId}`);
        console.log(`Name           : ${patient.name}`);
        console.log(`Age            : ${patient.age}`);
        console.log(`Condition      : ${history.type}`);

        // fromWhen may be null, so check before calling a Date method on it.
        // toISOString() gives "2015-03-10T00:00:00.000Z"; keep the date part.
        if (history.fromWhen !== null) {
            console.log(`Since          : ${history.fromWhen.toISOString().slice(0, 10)}`);
        }

        // condition ? valueIfTrue : valueIfFalse
        console.log(`Family history : ${history.familyHistory ? "Yes" : "No"}`);

        // 3b) "above 60" means > 60, so a patient aged exactly 60 is not included
        if (patient.age > 60) {
            console.log(`** ${patient.name} is a senior citizen **`);
        }

        console.log("-".repeat(40));
    }
}


// ---------------------------------------------------------------------------
// Task 4: categorize patients by medical history, using switch
// ---------------------------------------------------------------------------
export function categorizePatients(patients: Patient[]): void {
    for (const patient of patients) {
        let category: string;

        // Lower-case first, so "diabetes" and "Diabetes" match the same case.
        // Each `break` leaves the switch; without it the next case runs too.
        switch (patient.medicalHistory.type.toLowerCase()) {
            case "diabetes":
                category = "Diabetes";
                break;
            case "hypertension":
                category = "Hypertension";
                break;
            case "none":
                category = "None (no medical history)";
                break;
            default:   // anything not listed above
                category = `Other (${patient.medicalHistory.type})`;
        }

        console.log(`${patient.name} -> ${category}`);
    }
}
