// ============================================================================
// patient-interface.ts - the SHAPE of a patient (task 1)
// ============================================================================
// Only types live here. The other files bring them in with:
//     import type { Patient } from "./patient-interface.ts";
// ============================================================================


// The nested part: one medical condition.
export interface MedicalHistory {
    type: string;             // "Diabetes", "Hypertension", "None", ...
    fromWhen: Date | null;    // null when type is "None" (nothing ever started)
    familyHistory: boolean;   // does the condition run in the family?
}

export interface Patient {
    patientId: number;
    name: string;
    age: number;
    medicalHistory: MedicalHistory;   // an interface used inside another one
}
