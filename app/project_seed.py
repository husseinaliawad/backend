"""Non-destructive, one-time portfolio additions using the existing records table."""
import json

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.project_catalog import PROJECTS, same_project


def find_duplicate_project(session, record_model, payload, exclude_id=None):
    for record in session.scalars(select(record_model).where(record_model.kind == 'projects').order_by(record_model.id)):
        if record.id != exclude_id and same_project(json.loads(record.payload), payload):
            return record
    return None


def seed_portfolio_projects(engine, record_model):
    """Seed once per database; later dashboard edits and deletions remain authoritative.

    The marker and project are committed together. A database lock also protects
    against duplicate inserts when multiple deployment workers initialize at once.
    No tables, existing records, uploaded images, or credentials are reset.
    """
    results = []
    with Session(engine) as session:
        if engine.dialect.name == 'sqlite':
            session.connection().exec_driver_sql('BEGIN IMMEDIATE')
        elif engine.dialect.name == 'postgresql':
            session.execute(text('SELECT pg_advisory_xact_lock(:key)'), {'key': 1096306514})

        markers = {
            json.loads(record.payload).get('key')
            for record in session.scalars(select(record_model).where(record_model.kind == 'portfolio_seed'))
        }
        for initial in PROJECTS:
            marker_key = 'portfolio.' + initial['name'].casefold() + '.v1'
            if marker_key in markers:
                results.append({'name': initial['name'], 'action': 'already initialized'})
                continue
            existing = find_duplicate_project(session, record_model, initial)
            if existing:
                payload = json.loads(existing.payload)
                # Preserve any existing case-study information, including scope notes.
                extra = {key: payload.get(key) for key in ('extra', 'extra_ar') if payload.get(key)}
                payload.update(initial)
                payload.update(extra)
                if initial['name'] == 'Hawlak':
                    for field in ('extra', 'extra_ar'):
                        try:
                            detail = json.loads(payload[field])
                        except (ValueError, TypeError):
                            detail = {'text': payload[field]}
                        if not isinstance(detail, dict):
                            detail = {'text': payload[field]}
                        detail.setdefault('technologies', ['Laravel', 'PHP'])
                        payload[field] = json.dumps(detail, ensure_ascii=False)
                existing.payload = json.dumps(payload, ensure_ascii=False)
                project = existing
                action = 'updated existing project'
            else:
                project = record_model(kind='projects', payload=json.dumps(initial, ensure_ascii=False))
                session.add(project)
                action = 'added'
            session.flush()
            session.add(record_model(kind='portfolio_seed', payload=json.dumps({'key': marker_key, 'project_id': project.id})))
            results.append({'name': initial['name'], 'id': project.id, 'action': action})
        session.commit()
    return results
