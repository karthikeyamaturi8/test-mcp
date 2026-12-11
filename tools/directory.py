"""Fictional doctors and patients for the demo clinic."""

from datetime import date, time

from pydantic import BaseModel, ConfigDict


class Doctor(BaseModel):
    model_config = ConfigDict(frozen=True)

    doctor_id: str
    name: str
    specialty: str
    clinic: str


class Patient(BaseModel):
    model_config = ConfigDict(frozen=True)

    patient_id: str
    name: str
    date_of_birth: date


class DoctorList(BaseModel):
    doctors: list[Doctor]


class PatientList(BaseModel):
    patients: list[Patient]


DOCTORS = {
    doctor.doctor_id: doctor
    for doctor in (
        Doctor(doctor_id="d001", name="Dr. Maya Iyer", specialty="Family Medicine", clinic="Demo Health Centre"),
        Doctor(doctor_id="d002", name="Dr. Noah Chen", specialty="Dermatology", clinic="Demo Health Centre"),
        Doctor(doctor_id="d003", name="Dr. Leena Shah", specialty="Family Medicine", clinic="Demo Health Centre"),
        Doctor(doctor_id="d004", name="Dr. Arjun Rao", specialty="Pediatrics", clinic="Demo Health Centre"),
    )
}

OFFICE_HOURS = {
    "d001": (time(9), time(12)),
    "d002": (time(10), time(13)),
    "d003": (time(14), time(18)),
    "d004": (time(16), time(20)),
}

PATIENTS = {
    patient.patient_id: patient
    for patient in (
        Patient(patient_id="p001", name="Avery Chen", date_of_birth=date(1990, 5, 12)),
        Patient(patient_id="p002", name="Jordan Rivera", date_of_birth=date(1987, 9, 23)),
        Patient(patient_id="p003", name="Sam Patel", date_of_birth=date(2018, 3, 8)),
    )
}

PATIENT_ALLERGIES = {
    "p001": ("Latex",),
    "p002": (),
    "p003": ("Peanuts",),
}


def list_doctors(specialty: str | None = None) -> DoctorList:
    """List fictional doctors, optionally filtering by exact specialty (case-insensitive)."""
    doctors = list(DOCTORS.values())
    if specialty is not None:
        doctors = [doctor for doctor in doctors if doctor.specialty.casefold() == specialty.strip().casefold()]
    return DoctorList(doctors=doctors)


def get_doctor(doctor_id: str) -> Doctor:
    """Look up a fictional doctor by ID, such as d001."""
    try:
        return DOCTORS[doctor_id]
    except KeyError:
        raise ValueError(f"Unknown mock doctor ID: {doctor_id}") from None


def list_patients() -> PatientList:
    """List the fictional patient profiles that can be used to book appointments."""
    return PatientList(patients=list(PATIENTS.values()))


def get_patient(patient_id: str) -> Patient:
    try:
        return PATIENTS[patient_id]
    except KeyError:
        raise ValueError(f"Unknown mock patient ID: {patient_id}") from None
