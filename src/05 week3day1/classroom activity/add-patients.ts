// ============================================================================
// add-patients.ts - type in patients until you choose to stop (optional task 5)
// ============================================================================
// Run it (from this folder):  node add-patients.ts
// New patients are saved in patients.json, so main.ts shows them too.
// ============================================================================

// Node's built-in module for reading keyboard input.
import { createInterface } from "node:readline/promises";
import type { Patient } from "./patient-interface.ts";
import { addPatient, categorizePatients, displayPatients } from "./patient-functions.ts";
import { loadPatients, savePatients } from "./patient-storage.ts";

const rl = createInterface({ input: process.stdin, output: process.stdout });

// Like Python's input(). The answer arrives later, so the function is `async`
// and every caller must `await` it. trim() removes spaces at both ends.
async function ask(question: string): Promise<string> {
    return (await rl.question(question)).trim();
}

// The helpers below repeat their question until the answer is valid.

async function askText(question: string): Promise<string> {
    let answer = await ask(question);
    while (answer === "") {
        answer = await ask("Please enter a value: ");
    }
    return answer;
}

async function askAge(): Promise<number> {
    let answer = await ask("Age: ");
    // Input is always text. Accept 1 to 3 digits, no higher than 120.
    while (!/^\d{1,3}$/.test(answer) || Number(answer) > 120) {
        answer = await ask("Please enter a whole number from 0 to 120: ");
    }
    return Number(answer);
}

async function askYesNo(question: string): Promise<boolean> {
    let answer = (await ask(`${question} (y/n): `)).toLowerCase();
    while (answer !== "y" && answer !== "n") {
        answer = (await ask("Please type y or n: ")).toLowerCase();
    }
    return answer === "y";
}

// True only for a real calendar date written as YYYY-MM-DD.
// JavaScript turns 2024-02-31 into 2 March, so convert the date back to text
// and check that it still matches what was typed.
function isValidDate(text: string): boolean {
    const date = new Date(text);
    return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 10) === text;
}

async function askDate(question: string): Promise<Date> {
    let answer = await ask(question);
    while (!isValidDate(answer)) {
        answer = await ask("Please enter a real date as YYYY-MM-DD: ");
    }
    return new Date(answer);
}


// ---------------------------------------------------------------------------
// Task 5: keep adding patients until the user chooses to stop
// ---------------------------------------------------------------------------
async function addMultiplePatients(patients: Patient[]): Promise<void> {
    let addMore = true;

    while (addMore) {
        // Next free ID: one more than the highest so far (1 if there are none).
        // Unlike length + 1, this never repeats an ID if a patient was removed.
        const patientId = Math.max(0, ...patients.map((p) => p.patientId)) + 1;
        console.log(`\n--- New patient (ID ${patientId}) ---`);

        const name = await askText("Name: ");
        const age = await askAge();
        const type = await askText("Condition (Diabetes / Hypertension / None / other): ");

        // Only ask for a start date when there is a condition.
        let fromWhen: Date | null = null;
        if (type.toLowerCase() !== "none") {
            fromWhen = await askDate("Since when (YYYY-MM-DD): ");
        }

        const familyHistory = await askYesNo("Family history?");

        // `name` on its own is short for `name: name`.
        addPatient(patients, {
            patientId,
            name,
            age,
            medicalHistory: { type, fromWhen, familyHistory },
        });
        savePatients(patients);   // save each time, so stopping early loses nothing
        console.log(`Saved ${name} to patients.json`);

        addMore = await askYesNo("Add another patient?");   // "n" ends the loop
    }
}


const patients = loadPatients();   // everyone saved so far
await addMultiplePatients(patients);
rl.close();   // stop listening to the keyboard, so the program can end

console.log("\n===== All patients =====");
displayPatients(patients);

console.log("\n===== Patients by medical history =====");
categorizePatients(patients);
