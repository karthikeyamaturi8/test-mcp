"""Appointment scheduling and patient charts for the demo clinic."""

from datetime import date, datetime, time, timedelta, timezone
from threading import Lock
from typing import Annotated, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from tools.directory import (
    OFFICE_HOURS,
    PATIENT_ALLERGIES,
    Doctor,
    Patient,
    get_doctor,
    get_patient,
    list_doctors,
)


CLINIC_TIME_ZONE = "Asia/Kolkata"
CLINIC_TIME = timezone(timedelta(hours=5, minutes=30), CLINIC_TIME_ZONE)
SLOT_DURATION = timedelta(minutes=30)
ClockTime = Annotated[str, Field(pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")]
VisitReason = Annotated[str, Field(min_length=1, max_length=200)]
AppointmentStatus = Literal["scheduled", "cancelled", "completed"]


class Slot(BaseModel):
    doctor_id: str
    starts_at: datetime
    ends_at: datetime


class Availability(BaseModel):
    start_date: date
    end_date: date
    timezone: str
    slots: list[Slot]


class Appointment(BaseModel):
    model_config = ConfigDict(frozen=True)

    appointment_id: str
    doctor_id: str
    patient_id: str
    starts_at: datetime
    ends_at: datetime
    reason: str
    status: AppointmentStatus = "scheduled"


class AppointmentList(BaseModel):
    appointments: list[Appointment]


class EncounterNote(BaseModel):
    model_config = ConfigDict(frozen=True)

    appointment_id: str
    summary: str


class PatientChart(BaseModel):
    patient: Patient
    allergies: list[str]
    encounter_notes: list[EncounterNote]
    appointments: list[Appointment]


def _clinic_now() -> datetime:
    return datetime.now(CLINIC_TIME)


def _new_appointment(
    appointment_id: str,
    doctor_id: str,
    patient_id: str,
    starts_at: datetime,
    reason: str,
    status: AppointmentStatus = "scheduled",
) -> Appointment:
    return Appointment(
        appointment_id=appointment_id,
        doctor_id=doctor_id,
        patient_id=patient_id,
        starts_at=starts_at,
        ends_at=starts_at + SLOT_DURATION,
        reason=reason,
        status=status,
    )


def _seed_appointments(today: date) -> dict[str, Appointment]:
    return {
        appointment_id: _new_appointment(
            appointment_id, doctor_id, patient_id,
            datetime.combine(today + timedelta(days=offset), starts_at, CLINIC_TIME),
            reason, status,
        )
        for appointment_id, doctor_id, patient_id, offset, starts_at, reason, status in (
            ("a001", "d001", "p001", -7, time(9), "Annual wellness visit", "completed"),
            ("a002", "d004", "p003", 0, time(19, 30), "Routine visit", "scheduled"),
            ("a003", "d001", "p001", 1, time(9), "Follow-up visit", "scheduled"),
            ("a004", "d002", "p002", 3, time(10), "Initial consultation", "scheduled"),
        )
    }


_appointments = _seed_appointments(_clinic_now().date())
_encounter_notes = {
    "a001": EncounterNote(
        appointment_id="a001",
        summary="Annual wellness visit completed. Reviewed the fictional patient's history and updated their chart.",
    ),
}
_lock = Lock()


def _appointment(appointment_id: str) -> Appointment:
    try:
        return _appointments[appointment_id]
    except KeyError:
        raise ValueError(f"Unknown appointment ID: {appointment_id}") from None


def _bookable_start(doctor: Doctor, day: date, start_time: ClockTime, now: datetime) -> datetime:
    starts_at = datetime.combine(day, time.fromisoformat(start_time), CLINIC_TIME)
    if starts_at <= now:
        raise ValueError("Choose a future appointment start time in Asia/Kolkata.")
    opening, closing = OFFICE_HOURS[doctor.doctor_id]
    if not opening <= starts_at.time() < closing or starts_at.minute % 30:
        raise ValueError("Choose a 30-minute slot from find_available_slots.")
    return starts_at


def _ensure_available(
    doctor_id: str,
    patient_id: str,
    starts_at: datetime,
    ignore_id: str | None = None,
) -> None:
    for appointment in _appointments.values():
        if (
            appointment.appointment_id == ignore_id
            or appointment.status != "scheduled"
            or appointment.starts_at != starts_at
        ):
            continue
        if appointment.doctor_id == doctor_id:
            raise ValueError("The doctor already has an appointment at this time.")
        if appointment.patient_id == patient_id:
            raise ValueError("The patient already has an appointment at this time.")


def find_available_slots(
    start_date: date | None = None,
    end_date: date | None = None,
    doctor_id: str | None = None,
    specialty: str | None = None,
    patient_id: str | None = None,
) -> Availability:
    """Find open 30-minute slots in Asia/Kolkata. Dates are inclusive, up to 31 days.

    With no dates, search today through six days from today. With just a start
    date, search that day. A patient ID excludes times that patient has booked.
    """
    now = _clinic_now()
    first_day = start_date or now.date()
    last_day = end_date or start_date or (first_day + timedelta(days=6))
    if first_day < now.date():
        raise ValueError("Availability starts today or later in Asia/Kolkata.")
    days = (last_day - first_day).days + 1
    if not 1 <= days <= 31:
        raise ValueError("Choose an inclusive date range of 1 to 31 days.")
    if patient_id is not None:
        get_patient(patient_id)
    doctors = list_doctors(specialty).doctors
    if doctor_id is not None:
        get_doctor(doctor_id)
        doctors = [doctor for doctor in doctors if doctor.doctor_id == doctor_id]

    with _lock:
        scheduled = [appointment for appointment in _appointments.values() if appointment.status == "scheduled"]
    doctor_bookings = {(appointment.doctor_id, appointment.starts_at) for appointment in scheduled}
    patient_bookings = {appointment.starts_at for appointment in scheduled if appointment.patient_id == patient_id}
    slots = []
    for offset in range(days):
        day = first_day + timedelta(days=offset)
        for doctor in doctors:
            opening, closing = OFFICE_HOURS[doctor.doctor_id]
            starts_at = datetime.combine(day, opening, CLINIC_TIME)
            closes_at = datetime.combine(day, closing, CLINIC_TIME)
            while starts_at + SLOT_DURATION <= closes_at:
                if (
                    starts_at > now
                    and (doctor.doctor_id, starts_at) not in doctor_bookings
                    and starts_at not in patient_bookings
                ):
                    slots.append(Slot(
                        doctor_id=doctor.doctor_id,
                        starts_at=starts_at,
                        ends_at=starts_at + SLOT_DURATION,
                    ))
                starts_at += SLOT_DURATION
    slots.sort(key=lambda slot: (slot.starts_at, slot.doctor_id))
    return Availability(start_date=first_day, end_date=last_day, timezone=CLINIC_TIME_ZONE, slots=slots)


def book_appointment(
    patient_id: str,
    doctor_id: str,
    appointment_date: date,
    start_time: ClockTime,
    reason: VisitReason,
) -> Appointment:
    """Book an available slot for a fictional patient. Use YYYY-MM-DD and HH:MM in Asia/Kolkata."""
    get_patient(patient_id)
    doctor = get_doctor(doctor_id)
    reason = reason.strip()
    if not 1 <= len(reason) <= 200:
        raise ValueError("Enter a fictional visit reason of 1 to 200 characters.")
    with _lock:
        starts_at = _bookable_start(doctor, appointment_date, start_time, _clinic_now())
        for appointment in _appointments.values():
            if (
                appointment.status == "scheduled"
                and appointment.patient_id == patient_id
                and appointment.doctor_id == doctor_id
                and appointment.starts_at == starts_at
                and appointment.reason == reason
            ):
                return appointment
        _ensure_available(doctor_id, patient_id, starts_at)
        appointment_id = str(uuid4())
        appointment = _new_appointment(appointment_id, doctor_id, patient_id, starts_at, reason)
        _appointments[appointment_id] = appointment
        return appointment


def list_appointments(
    patient_id: str | None = None,
    doctor_id: str | None = None,
    status: AppointmentStatus | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
) -> AppointmentList:
    """List fictional appointments with optional patient, doctor, status, and inclusive date filters."""
    if patient_id is not None:
        get_patient(patient_id)
    if doctor_id is not None:
        get_doctor(doctor_id)
    if start_date is not None and end_date is not None and start_date > end_date:
        raise ValueError("End date must be on or after start date.")
    with _lock:
        appointments = [
            appointment for appointment in _appointments.values()
            if (patient_id is None or appointment.patient_id == patient_id)
            and (doctor_id is None or appointment.doctor_id == doctor_id)
            and (status is None or appointment.status == status)
            and (start_date is None or appointment.starts_at.date() >= start_date)
            and (end_date is None or appointment.starts_at.date() <= end_date)
        ]
    appointments.sort(key=lambda appointment: (appointment.starts_at, appointment.appointment_id))
    return AppointmentList(appointments=appointments)


def get_appointment(appointment_id: str) -> Appointment:
    """Look up a fictional appointment by ID, such as a003."""
    with _lock:
        return _appointment(appointment_id)


def get_patient_chart(patient_id: str) -> PatientChart:
    """Show a fictional patient's profile, recorded allergies, encounter notes, and appointments."""
    patient = get_patient(patient_id)
    appointments = list_appointments(patient_id=patient_id).appointments
    encounter_notes = [
        _encounter_notes[appointment.appointment_id]
        for appointment in appointments
        if appointment.appointment_id in _encounter_notes
    ]
    return PatientChart(
        patient=patient,
        allergies=list(PATIENT_ALLERGIES[patient_id]),
        encounter_notes=encounter_notes,
        appointments=appointments,
    )


def reschedule_appointment(
    appointment_id: str,
    appointment_date: date,
    start_time: ClockTime,
    doctor_id: str | None = None,
) -> Appointment:
    """Move a future scheduled appointment to an available slot. Omit doctor ID to keep the same doctor."""
    with _lock:
        appointment = _appointment(appointment_id)
        now = _clinic_now()
        if appointment.status != "scheduled" or appointment.starts_at <= now:
            raise ValueError("Only future scheduled appointments can be rescheduled.")
        doctor = get_doctor(doctor_id if doctor_id is not None else appointment.doctor_id)
        starts_at = _bookable_start(doctor, appointment_date, start_time, now)
        _ensure_available(doctor.doctor_id, appointment.patient_id, starts_at, ignore_id=appointment_id)
        updated = _new_appointment(
            appointment_id, doctor.doctor_id, appointment.patient_id, starts_at, appointment.reason,
        )
        _appointments[appointment_id] = updated
        return updated


def cancel_appointment(appointment_id: str) -> Appointment:
    """Cancel a future appointment and free its slot. The cancelled visit stays in the chart."""
    with _lock:
        appointment = _appointment(appointment_id)
        if appointment.status == "cancelled":
            return appointment
        if appointment.status != "scheduled" or appointment.starts_at <= _clinic_now():
            raise ValueError("Only future scheduled appointments can be cancelled.")
        cancelled = appointment.model_copy(update={"status": "cancelled"})
        _appointments[appointment_id] = cancelled
        return cancelled
