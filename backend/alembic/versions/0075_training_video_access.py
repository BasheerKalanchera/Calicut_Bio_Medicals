"""training videos: who may open which file in Supabase Storage

Revision ID: 0075
Revises: 0074
Create Date: 2026-12-26

docs/Training-Videos-Page-Implementation-Plan.md, D13, D16 and section 6.

The `training-videos` bucket is private and its files are fetched with the
person's own Supabase login, so Supabase itself has to know who may read
what: one folder per audience, one `SELECT` policy on `storage.objects`
calling a function that reads the caller's role. No insert, update or delete
policy. An unknown folder or role is refused.

The function is needed because direct logins can't read `user_profile` and
`role`.

Skipped, with a printed line, where Supabase's parts are missing (the
`postgres:17` rehearsal copy).

After a restore the policy and the function's rights don't come back:
re-run `UPGRADE_SQL` (it can be run again safely).
"""

from alembic import op
from sqlalchemy import text

revision = "0075"
down_revision = "0074"
branch_labels = None
depends_on = None


UPGRADE_SQL = (
    """
    CREATE OR REPLACE FUNCTION public.cabio_can_watch_training_video(p_path text)
    RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path = public, pg_temp
    AS $$
        SELECT EXISTS (
            SELECT 1
            FROM public.user_profile u
            JOIN public.role r ON r.id = u.role_id
            WHERE u.id = auth.uid()
              AND u.is_active IS TRUE
              AND (
                  (split_part(p_path, '/', 1) = 'everyone'
                   AND r.role_name IN ('Sales Staff', 'Area Manager',
                                       'SBU Manager', 'General Manager', 'Admin'))
                  OR (split_part(p_path, '/', 1) = 'managers'
                      AND r.role_name IN ('Area Manager', 'SBU Manager',
                                          'General Manager', 'Admin'))
                  OR (split_part(p_path, '/', 1) = 'general-manager'
                      AND r.role_name IN ('General Manager', 'Admin'))
              )
        )
    $$
    """,
    "REVOKE ALL ON FUNCTION public.cabio_can_watch_training_video(text) FROM PUBLIC, anon",
    "GRANT EXECUTE ON FUNCTION public.cabio_can_watch_training_video(text) TO authenticated",
    "DROP POLICY IF EXISTS training_videos_read ON storage.objects",
    """
    CREATE POLICY training_videos_read ON storage.objects
    FOR SELECT TO authenticated
    USING (
        bucket_id = 'training-videos'
        AND public.cabio_can_watch_training_video(name)
    )
    """,
)


def _has_supabase_parts() -> bool:
    return op.get_bind().execute(
        text(
            "SELECT to_regclass('storage.objects') IS NOT NULL "
            "AND to_regprocedure('auth.uid()') IS NOT NULL "
            "AND EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'authenticated')"
        )
    ).scalar()


def upgrade() -> None:
    if not _has_supabase_parts():
        print("0075: Supabase storage/auth not found, training video rule skipped")
        return
    for statement in UPGRADE_SQL:
        op.execute(statement)


def downgrade() -> None:
    if not _has_supabase_parts():
        return
    op.execute("DROP POLICY IF EXISTS training_videos_read ON storage.objects")
    op.execute("DROP FUNCTION IF EXISTS public.cabio_can_watch_training_video(text)")
