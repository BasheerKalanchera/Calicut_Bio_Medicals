-- ==============================================================================
-- CABIO SALES OS - PHYSICAL SCHEMA
-- Target: PostgreSQL 17 / Supabase
-- ==============================================================================
--
-- THIS FILE IS MACHINE-GENERATED. DO NOT HAND-EDIT.
--
-- Source of truth for the schema is the Alembic migration chain
-- (backend/alembic/versions/). This file is a read-only reference snapshot,
-- regenerated from a fully-migrated database via `pg_dump --schema-only` --
-- it is not consumed by Alembic or the application at runtime, and cannot be
-- used as an `alembic stamp <rev>` checkpoint.
--
-- Regenerated 2027-01-01 from the Dev database, catching up migration
-- 0081: help_faq: each help question becomes its own row
-- See docs/Backend-Implementation-Standards.md's migration workflow.
--
-- Regenerate with: .\scripts\regen_physical_schema.ps1
-- (never a raw pg_dump command -- see that script's own header for why)
-- ==============================================================================
--
-- PostgreSQL database dump
--

\restrict abw0GgpE9dttSdz1x9frmT6KEJHgQ69JteLivn2V9wRgjBwPDCKi77NWuCvarCR

-- Dumped from database version 17.6
-- Dumped by pg_dump version 17.11 (Debian 17.11-1.pgdg13+2)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: public; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA public;


--
-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON SCHEMA public IS 'standard public schema';


--
-- Name: audit_log_row_change(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.audit_log_row_change() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO 'public'
    AS $_$
DECLARE
    row_data jsonb;
    parent_tables text[];
    parent_fks text[];
    parent_table text;
    parent_id uuid;
    parent_created timestamptz;
    parent_rows int;
    rec_id uuid;
    diff_old jsonb;
    diff_new jsonb;
BEGIN
    row_data := CASE WHEN TG_OP = 'DELETE' THEN to_jsonb(OLD) ELSE to_jsonb(NEW) END;

    -- Line tables: find the parent record this row belongs to.
    IF TG_NARGS >= 2 THEN
        parent_tables := string_to_array(TG_ARGV[0], ',');
        parent_fks := string_to_array(TG_ARGV[1], ',');
        FOR i IN 1 .. array_length(parent_fks, 1) LOOP
            IF row_data ->> parent_fks[i] IS NOT NULL THEN
                parent_table := parent_tables[i];
                parent_id := (row_data ->> parent_fks[i])::uuid;
                EXIT;
            END IF;
        END LOOP;
        IF parent_id IS NOT NULL THEN
            EXECUTE format('SELECT created_at FROM %I WHERE id = $1', parent_table)
                INTO parent_created USING parent_id;
            -- EXECUTE doesn't set FOUND; ROW_COUNT is the reliable check.
            GET DIAGNOSTICS parent_rows = ROW_COUNT;
            IF parent_rows = 0 THEN
                -- Parent already gone: a cascaded delete; the parent's own removal is logged.
                RETURN NULL;
            END IF;
        END IF;
    END IF;

    rec_id := COALESCE((row_data ->> 'id')::uuid, parent_id);

    IF TG_OP = 'DELETE' THEN
        INSERT INTO audit_log (table_name, record_id, action, changed_by, old_data, new_data)
        VALUES (TG_TABLE_NAME, rec_id, TG_OP, cabio_app_uid(), row_data, NULL);

    ELSIF TG_OP = 'INSERT' THEN
        -- Lines saved together with a brand-new parent are part of its creation.
        IF parent_created IS NOT NULL AND parent_created = now() THEN
            RETURN NULL;
        END IF;
        INSERT INTO audit_log (table_name, record_id, action, changed_by, old_data, new_data)
        VALUES (TG_TABLE_NAME, rec_id, TG_OP, cabio_app_uid(), NULL, row_data);

    ELSE
        SELECT jsonb_object_agg(o.key, o.value), jsonb_object_agg(o.key, n.value)
        INTO diff_old, diff_new
        FROM jsonb_each(to_jsonb(OLD)) o
        JOIN jsonb_each(to_jsonb(NEW)) n USING (key)
        WHERE o.value IS DISTINCT FROM n.value
          AND o.key NOT IN ('updated_at', 'updated_by');

        IF diff_old IS NOT NULL THEN
            INSERT INTO audit_log (table_name, record_id, action, changed_by, old_data, new_data)
            VALUES (TG_TABLE_NAME, rec_id, TG_OP, cabio_app_uid(), diff_old, diff_new);
        END IF;
    END IF;
    RETURN NULL;
END;
$_$;


--
-- Name: cabio_app_account_last_contact(uuid[], uuid, text[]); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_account_last_contact(p_account_ids uuid[], p_sbu_id uuid, p_contact_types text[]) RETURNS TABLE(account_id uuid, last_contact_at timestamp with time zone, last_contact_by text, active_opportunity_count integer)
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
            SELECT
                ids.account_id,
                lc.activity_date,
                lc.display_name::text,
                COALESCE(ao.n, 0)::integer
            FROM unnest(p_account_ids) AS ids(account_id)
            LEFT JOIN LATERAL (
                SELECT act.activity_date, up.display_name
                FROM activity act
                JOIN user_profile up ON up.id = act.user_id
                WHERE act.account_id = ids.account_id
                  AND act.activity_type = ANY (p_contact_types)
                  AND act.activity_date <= now()
                  AND (p_sbu_id IS NULL OR up.sbu_id IS NULL OR up.sbu_id = p_sbu_id)
                  AND NOT (
                      act.opportunity_id IS NOT NULL
                      AND EXISTS (
                          SELECT 1 FROM opportunity_item oi
                          WHERE oi.opportunity_id = act.opportunity_id AND oi.line_type <> 'BUYBACK'
                      )
                      AND NOT EXISTS (
                          SELECT 1 FROM opportunity_item oi
                          JOIN product p ON p.id = oi.product_id
                          WHERE oi.opportunity_id = act.opportunity_id
                            AND oi.line_type <> 'BUYBACK'
                            AND p.product_type <> 'ACCESSORY'
                      )
                  )
                ORDER BY act.activity_date DESC, act.created_at DESC
                LIMIT 1
            ) lc ON true
            LEFT JOIN LATERAL (
                SELECT count(*) AS n
                FROM opportunity o
                JOIN opportunity_status os ON os.id = o.status_id
                WHERE o.account_id = ids.account_id
                  AND os.status_code = 'ACTIVE'
                  AND (p_sbu_id IS NULL OR o.sbu_id = p_sbu_id)
            ) ao ON true
            WHERE cabio_app_role_name() IN ('Admin', 'General Manager')
               OR (p_sbu_id IS NOT NULL AND p_sbu_id = cabio_app_sbu_id())
        $$;


--
-- Name: cabio_app_account_opportunities(uuid); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_account_opportunities(p_account_id uuid) RETURNS TABLE(id uuid, name text)
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
            SELECT o.id, o.name FROM opportunity o
            WHERE o.account_id = p_account_id
            ORDER BY o.name
        $$;


--
-- Name: cabio_app_assigned_reminder(uuid); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_assigned_reminder(p_opportunity_id uuid) RETURNS boolean
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
            SELECT EXISTS (
                SELECT 1 FROM reminder r
                JOIN activity a ON a.id = r.activity_id
                WHERE a.opportunity_id = p_opportunity_id
                  AND r.assigned_to_user_id = cabio_app_uid()
            )
        $$;


--
-- Name: cabio_app_has_split(uuid); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_has_split(p_opportunity_id uuid) RETURNS boolean
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
            SELECT EXISTS (
                SELECT 1 FROM split
                WHERE opportunity_id = p_opportunity_id
                  AND user_id = cabio_app_uid()
            )
        $$;


--
-- Name: cabio_app_is_above(uuid); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_is_above(p_user_id uuid) RETURNS boolean
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
            WITH RECURSIVE chain(id) AS (
                SELECT manager_id FROM user_profile
                WHERE id = p_user_id AND manager_id IS NOT NULL
                UNION
                SELECT up.manager_id FROM user_profile up
                JOIN chain c ON up.id = c.id
                WHERE up.manager_id IS NOT NULL
            )
            SELECT EXISTS (SELECT 1 FROM chain WHERE id = cabio_app_uid())
        $$;


--
-- Name: cabio_app_opportunity_in_account(uuid, uuid); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_opportunity_in_account(p_opportunity_id uuid, p_account_id uuid) RETURNS boolean
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
            SELECT EXISTS (
                SELECT 1 FROM opportunity
                WHERE id = p_opportunity_id AND account_id = p_account_id
            )
        $$;


--
-- Name: cabio_app_plan_overlap(uuid[], uuid, text); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_plan_overlap(p_account_ids uuid[], p_sbu_id uuid, p_period text) RETURNS TABLE(account_id uuid, display_name text)
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
            SELECT tpa.account_id, up.display_name::text
            FROM target_plan_account tpa
            JOIN target_plan tp ON tp.id = tpa.target_plan_id
            JOIN user_profile up ON up.id = tp.user_id
            WHERE tpa.account_id = ANY (p_account_ids)
              AND tp.sbu_id = p_sbu_id
              AND tp.planning_period = p_period
              AND tp.status <> 'DRAFT'
              AND tp.user_id <> cabio_app_uid()
              AND (
                  p_sbu_id = cabio_app_sbu_id()
                  OR cabio_app_role_name() IN ('Admin', 'General Manager')
              )
            ORDER BY up.display_name
        $$;


--
-- Name: cabio_app_role_id(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_role_id() RETURNS uuid
    LANGUAGE sql STABLE
    AS $$ SELECT NULLIF(current_setting('app.current_role_id', true), '')::uuid $$;


--
-- Name: cabio_app_role_name(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_role_name() RETURNS text
    LANGUAGE sql STABLE
    AS $$ SELECT role_name FROM role WHERE id = cabio_app_role_id() $$;


--
-- Name: cabio_app_sbu_id(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_sbu_id() RETURNS uuid
    LANGUAGE sql STABLE
    AS $$ SELECT NULLIF(current_setting('app.current_sbu_id', true), '')::uuid $$;


--
-- Name: cabio_app_sbu_targets(text); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_sbu_targets(p_period text) RETURNS TABLE(sbu_id uuid, target_amount_lakhs numeric)
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
            SELECT s.id,
                   CASE
                       WHEN cabio_app_role_name() IN ('Admin', 'General Manager')
                         OR (cabio_app_role_name() = 'SBU Manager' AND s.id = cabio_app_sbu_id())
                       THEN (
                           SELECT sum(bvt.vendor_target_amount_lakhs)
                           FROM brand_vendor_target bvt
                           JOIN brand b ON b.id = bvt.brand_id
                           WHERE b.sbu_id = s.id AND bvt.planning_period = p_period
                       )
                   END
            FROM sbu s
            WHERE s.is_active IS NOT false
        $$;


--
-- Name: cabio_app_uid(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_uid() RETURNS uuid
    LANGUAGE sql STABLE
    AS $$ SELECT NULLIF(current_setting('app.current_user_id', true), '')::uuid $$;


--
-- Name: cabio_app_user_role_name(uuid); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_app_user_role_name(p_user_id uuid) RETURNS text
    LANGUAGE sql STABLE
    AS $$
            SELECT r.role_name FROM user_profile up
            JOIN role r ON r.id = up.role_id
            WHERE up.id = p_user_id
        $$;


--
-- Name: cabio_can_watch_training_video(text); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.cabio_can_watch_training_video(p_path text) RETURNS boolean
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO 'public', 'pg_temp'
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
    $$;


--
-- Name: trg_activity_account_required_fn(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.trg_activity_account_required_fn() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'public'
    AS $$
        BEGIN
            IF NEW.account_id IS NULL AND EXISTS (
                SELECT 1 FROM activity_type_ref t
                WHERE t.code = NEW.activity_type AND t.needs_account
            ) THEN
                RAISE EXCEPTION 'activity type % needs a hospital (account_id)', NEW.activity_type
                    USING ERRCODE = 'check_violation', CONSTRAINT = 'chk_activity_account_required';
            END IF;
            RETURN NEW;
        END;
        $$;


--
-- Name: trg_model_sync_sbu_fn(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.trg_model_sync_sbu_fn() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
        BEGIN
            NEW.sbu_id := (SELECT sbu_id FROM brand WHERE id = NEW.brand_id);
            RETURN NEW;
        END;
        $$;


--
-- Name: trg_product_sync_brand_category_name_fn(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.trg_product_sync_brand_category_name_fn() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
        BEGIN
            NEW.brand_id := (SELECT brand_id FROM model WHERE id = NEW.model_id);
            NEW.category_id := (SELECT category_id FROM model WHERE id = NEW.model_id);
            NEW.name := (
                SELECT b.name || ' ' || m.name || ' ' || c.name
                FROM model m JOIN brand b ON b.id = m.brand_id
                             JOIN category c ON c.id = m.category_id
                WHERE m.id = NEW.model_id
            );
            RETURN NEW;
        END;
        $$;


--
-- Name: update_updated_at(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.update_updated_at() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    NEW.updated_at = NOW();
    -- No app user (direct database edit or script): don't leave the last
    -- app editor's name on the record.
    IF cabio_app_uid() IS NULL AND to_jsonb(NEW) ? 'updated_by' THEN
        NEW.updated_by := NULL;
    END IF;
    RETURN NEW;
END;
$$;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: account; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.account (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    parent_account_id uuid,
    name character varying(255) NOT NULL,
    payer_behavior character varying(50),
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    zone_id uuid NOT NULL,
    customer_type character varying(50),
    business_potential character varying(20) DEFAULT 'NOT_CLASSIFIED'::character varying NOT NULL,
    business_potential_notes text,
    business_potential_set_by uuid,
    business_potential_set_at timestamp with time zone,
    CONSTRAINT account_payer_behavior_check CHECK (((payer_behavior)::text = ANY ((ARRAY['GOOD'::character varying, 'AVERAGE'::character varying, 'PROBLEMATIC'::character varying, 'UNKNOWN'::character varying])::text[]))),
    CONSTRAINT ck_account_business_potential CHECK (((business_potential)::text = ANY ((ARRAY['HIGH'::character varying, 'MEDIUM'::character varying, 'LOW'::character varying, 'NOT_CLASSIFIED'::character varying])::text[]))),
    CONSTRAINT ck_account_customer_type CHECK (((customer_type)::text = ANY ((ARRAY['MULTISPECIALITY_HOSPITAL'::character varying, 'SPECIALTY_HOSPITAL'::character varying, 'DIAGNOSTIC_CENTER'::character varying, 'CLINIC'::character varying, 'DEALER'::character varying, 'MEDICAL_COLLEGE_HOSPITAL'::character varying, 'GOVERNMENT_HOSPITAL'::character varying, 'OTHER'::character varying])::text[])))
);


--
-- Name: activity; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.activity (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    account_id uuid,
    project_id uuid,
    opportunity_id uuid,
    user_id uuid NOT NULL,
    activity_type character varying(50) NOT NULL,
    activity_date timestamp with time zone NOT NULL,
    notes text,
    created_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    outcome_notes text
);


--
-- Name: activity_comment; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.activity_comment (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    activity_id uuid NOT NULL,
    body text NOT NULL,
    created_at timestamp with time zone DEFAULT now(),
    created_by uuid NOT NULL
);


--
-- Name: activity_type_ref; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.activity_type_ref (
    code character varying(50) NOT NULL,
    label character varying(100) NOT NULL,
    sort_order smallint NOT NULL,
    counts_as_contact boolean NOT NULL,
    needs_next_action boolean NOT NULL,
    needs_account boolean NOT NULL,
    opportunity_rule character varying(20) NOT NULL,
    needs_outcome_notes boolean NOT NULL,
    is_active boolean DEFAULT true NOT NULL,
    CONSTRAINT chk_activity_type_ref_opportunity_rule CHECK (((opportunity_rule)::text = ANY ((ARRAY['REQUIRED'::character varying, 'OPTIONAL'::character varying, 'NOT_OFFERED'::character varying])::text[])))
);


--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


--
-- Name: audit_log; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.audit_log (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    table_name text NOT NULL,
    record_id uuid NOT NULL,
    action text NOT NULL,
    changed_by uuid,
    changed_at timestamp with time zone DEFAULT now() NOT NULL,
    old_data jsonb,
    new_data jsonb,
    CONSTRAINT ck_audit_log_action CHECK ((action = ANY (ARRAY['INSERT'::text, 'UPDATE'::text, 'DELETE'::text])))
);


--
-- Name: brand; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.brand (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    sbu_id uuid NOT NULL,
    name character varying(100) NOT NULL,
    is_active boolean DEFAULT true NOT NULL,
    year_start_month smallint DEFAULT 1 NOT NULL,
    CONSTRAINT ck_brand_year_start_month CHECK ((year_start_month = ANY (ARRAY[1, 4, 7, 10])))
);


--
-- Name: brand_annual_target; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.brand_annual_target (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    brand_id uuid NOT NULL,
    start_year integer NOT NULL,
    vendor_amount_lakhs numeric(15,2) NOT NULL,
    stretch_pct numeric(5,2) DEFAULT 0 NOT NULL,
    pct_jan_mar numeric(5,2),
    pct_apr_jun numeric(5,2),
    pct_jul_sep numeric(5,2),
    pct_oct_dec numeric(5,2),
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid,
    CONSTRAINT ck_brand_annual_target_pattern CHECK ((((pct_jan_mar IS NULL) AND (pct_apr_jun IS NULL) AND (pct_jul_sep IS NULL) AND (pct_oct_dec IS NULL)) OR ((pct_jan_mar >= (0)::numeric) AND (pct_apr_jun >= (0)::numeric) AND (pct_jul_sep >= (0)::numeric) AND (pct_oct_dec >= (0)::numeric) AND ((((pct_jan_mar + pct_apr_jun) + pct_jul_sep) + pct_oct_dec) = (100)::numeric)))),
    CONSTRAINT ck_brand_annual_target_stretch_nonneg CHECK ((stretch_pct >= (0)::numeric)),
    CONSTRAINT ck_brand_annual_target_vendor_nonneg CHECK ((vendor_amount_lakhs >= (0)::numeric))
);


--
-- Name: brand_vendor_target; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.brand_vendor_target (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    brand_id uuid NOT NULL,
    planning_period character varying(10) NOT NULL,
    vendor_target_amount_lakhs numeric(15,2) NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid,
    set_by_hand boolean DEFAULT false NOT NULL,
    CONSTRAINT ck_brand_vendor_target_planning_period CHECK (((planning_period)::text ~ '^\d{4}-Q[1-4]$'::text))
);


--
-- Name: category; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.category (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    sbu_id uuid NOT NULL,
    name character varying(100) NOT NULL,
    is_active boolean DEFAULT true NOT NULL
);


--
-- Name: document; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.document (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    file_name character varying(255) NOT NULL,
    file_type character varying(100) NOT NULL,
    file_size_bytes integer,
    storage_path character varying(500) NOT NULL,
    account_id uuid,
    project_id uuid,
    opportunity_id uuid,
    product_id uuid,
    uploaded_by_user_id uuid NOT NULL,
    uploaded_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_document_context CHECK (((account_id IS NOT NULL) OR (project_id IS NOT NULL) OR (opportunity_id IS NOT NULL) OR (product_id IS NOT NULL)))
);


--
-- Name: gate_override_reason; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.gate_override_reason (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    reason_code character varying(50) NOT NULL,
    reason_name character varying(100) NOT NULL,
    is_active boolean DEFAULT true
);


--
-- Name: help_faq; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.help_faq (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    question character varying(100) NOT NULL,
    answer text NOT NULL,
    audience character varying(20) NOT NULL,
    is_common_task boolean DEFAULT false NOT NULL,
    screens jsonb NOT NULL,
    is_hidden boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid,
    CONSTRAINT ck_help_faq_audience CHECK (((audience)::text = ANY ((ARRAY['EVERYONE'::character varying, 'MANAGERS'::character varying, 'ADMIN_GM'::character varying])::text[]))),
    CONSTRAINT ck_help_faq_placed CHECK ((is_common_task OR (jsonb_array_length(screens) > 0)))
);


--
-- Name: help_page; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.help_page (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    view_id character varying(50) NOT NULL,
    title character varying(100) NOT NULL,
    sections jsonb DEFAULT '[]'::jsonb NOT NULL,
    manager_note text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid,
    purpose text,
    question_order jsonb DEFAULT '[]'::jsonb NOT NULL
);


--
-- Name: hold_reason; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.hold_reason (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    reason_code character varying(50) NOT NULL,
    reason_name character varying(100) NOT NULL,
    is_active boolean DEFAULT true
);


--
-- Name: installed_asset; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.installed_asset (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    account_id uuid NOT NULL,
    product_id uuid,
    is_competitor_equipment boolean DEFAULT false NOT NULL,
    competitor_product_name character varying(255),
    installation_date date,
    department character varying(100),
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    CONSTRAINT chk_competitor_equipment CHECK ((((is_competitor_equipment = false) AND (product_id IS NOT NULL)) OR (is_competitor_equipment = true)))
);


--
-- Name: lead_source; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.lead_source (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    name character varying(100) NOT NULL,
    description text,
    is_active boolean DEFAULT true,
    is_marketing_source boolean DEFAULT false NOT NULL
);


--
-- Name: loss_reason; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.loss_reason (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    reason_code character varying(50) NOT NULL,
    reason_name character varying(100) NOT NULL,
    is_active boolean DEFAULT true
);


--
-- Name: marketing_lead; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.marketing_lead (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    account_id uuid,
    sbu_id uuid NOT NULL,
    lead_source_id uuid NOT NULL,
    event_name character varying(255),
    raw_interest_note text,
    product_id uuid,
    assigned_to_user_id uuid NOT NULL,
    status character varying(20) DEFAULT 'NEW'::character varying NOT NULL,
    discard_reason character varying(20),
    discard_note text,
    converted_opportunity_id uuid,
    created_by uuid,
    created_at timestamp with time zone DEFAULT now(),
    reviewed_by uuid,
    reviewed_at timestamp with time zone,
    first_viewed_at timestamp with time zone,
    CONSTRAINT ck_marketing_lead_discard_reason CHECK (((discard_reason IS NULL) OR ((discard_reason)::text = ANY ((ARRAY['DUPLICATE'::character varying, 'NOT_INTERESTED'::character varying, 'UNABLE_TO_CONTACT'::character varying, 'JUNK'::character varying])::text[])))),
    CONSTRAINT ck_marketing_lead_status CHECK (((status)::text = ANY ((ARRAY['NEW'::character varying, 'CONVERTED'::character varying, 'DISCARDED'::character varying])::text[])))
);


--
-- Name: marketing_lead_comment; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.marketing_lead_comment (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    marketing_lead_id uuid NOT NULL,
    body text NOT NULL,
    created_at timestamp with time zone DEFAULT now(),
    created_by uuid NOT NULL
);


--
-- Name: model; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.model (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    brand_id uuid NOT NULL,
    category_id uuid NOT NULL,
    sbu_id uuid NOT NULL,
    name character varying(100) NOT NULL,
    is_active boolean DEFAULT true NOT NULL
);


--
-- Name: notification; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notification (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    recipient_user_id uuid NOT NULL,
    type character varying(50) NOT NULL,
    entity_type character varying(50) NOT NULL,
    entity_id uuid NOT NULL,
    created_by uuid NOT NULL,
    is_urgent boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone DEFAULT now(),
    read_at timestamp with time zone
);


--
-- Name: opportunity; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.opportunity (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    name character varying(255) NOT NULL,
    account_id uuid NOT NULL,
    project_id uuid,
    owner_id uuid NOT NULL,
    stage_id uuid NOT NULL,
    status_id uuid NOT NULL,
    win_probability numeric(5,2) NOT NULL,
    lead_source_id uuid,
    indicative_value numeric(15,2),
    expected_closure_date date,
    loss_reason_id uuid,
    loss_notes text,
    competitor_name character varying(255),
    hold_reason_id uuid,
    reactivation_date date,
    demo_start_date date,
    demo_end_date date,
    po_number character varying(100),
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    sbu_id uuid NOT NULL,
    referred_by_user_id uuid,
    referred_by_note text,
    gate_override_approver_id uuid,
    gate_override_reason_id uuid,
    gate_override_note text,
    gate_override_set_at timestamp with time zone,
    gate_override_set_by uuid,
    high_priority_manual boolean DEFAULT false NOT NULL,
    closed_at timestamp with time zone,
    full_payment_confirmed_at timestamp with time zone,
    full_payment_confirmed_by uuid,
    full_payment_note text,
    po_date date,
    competitor_product_name character varying(255),
    CONSTRAINT ck_opportunity_full_payment_confirmed_pair CHECK (((full_payment_confirmed_at IS NULL) = (full_payment_confirmed_by IS NULL))),
    CONSTRAINT ck_opportunity_gate_override_reason_required CHECK (((gate_override_approver_id IS NULL) OR (gate_override_reason_id IS NOT NULL))),
    CONSTRAINT ck_opportunity_referral_not_both CHECK ((NOT ((referred_by_user_id IS NOT NULL) AND (referred_by_note IS NOT NULL)))),
    CONSTRAINT opportunity_win_probability_check CHECK (((win_probability >= (0)::numeric) AND (win_probability <= (100)::numeric)))
);


--
-- Name: opportunity_item; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.opportunity_item (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    opportunity_id uuid NOT NULL,
    product_id uuid,
    quantity integer NOT NULL,
    unit_price_lakhs numeric(15,2) NOT NULL,
    discount_lakhs numeric(15,2) DEFAULT 0 NOT NULL,
    extended_value_lakhs numeric(15,2) GENERATED ALWAYS AS ((((quantity)::numeric * unit_price_lakhs) - discount_lakhs)) STORED,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    line_type character varying(20) DEFAULT 'PRODUCT'::character varying NOT NULL,
    description text,
    cost_at_won_lakhs numeric(15,2),
    cost_filled_in_later boolean DEFAULT false NOT NULL,
    CONSTRAINT ck_opportunity_item_cost_at_won_non_negative CHECK (((cost_at_won_lakhs IS NULL) OR (cost_at_won_lakhs >= (0)::numeric))),
    CONSTRAINT ck_opportunity_item_line_type CHECK (((line_type)::text = ANY ((ARRAY['PRODUCT'::character varying, 'BUYBACK'::character varying])::text[]))),
    CONSTRAINT ck_opportunity_item_product_id_or_buyback CHECK (((product_id IS NOT NULL) OR ((line_type)::text = 'BUYBACK'::text))),
    CONSTRAINT opportunity_item_quantity_check CHECK ((quantity > 0))
);


--
-- Name: opportunity_stage; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.opportunity_stage (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    stage_code character varying(50) NOT NULL,
    stage_name character varying(100) NOT NULL,
    display_order integer NOT NULL,
    default_win_probability numeric(5,2) NOT NULL,
    is_active boolean DEFAULT true,
    CONSTRAINT opportunity_stage_default_win_probability_check CHECK (((default_win_probability >= (0)::numeric) AND (default_win_probability <= (100)::numeric)))
);


--
-- Name: opportunity_stakeholder; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.opportunity_stakeholder (
    opportunity_id uuid NOT NULL,
    stakeholder_id uuid NOT NULL,
    influence_level character varying(50),
    decision_role character varying(100),
    notes text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    CONSTRAINT opportunity_stakeholder_influence_level_check CHECK (((influence_level)::text = ANY ((ARRAY['HIGH'::character varying, 'MEDIUM'::character varying, 'LOW'::character varying])::text[])))
);


--
-- Name: opportunity_status; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.opportunity_status (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    status_code character varying(50) NOT NULL,
    status_name character varying(100) NOT NULL,
    is_terminal boolean DEFAULT false NOT NULL,
    is_system_generated boolean DEFAULT false NOT NULL,
    is_active boolean DEFAULT true
);


--
-- Name: person_quarter_target; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.person_quarter_target (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    user_id uuid NOT NULL,
    sbu_id uuid NOT NULL,
    planning_period character varying(10) NOT NULL,
    target_amount_lakhs numeric(15,2) NOT NULL,
    set_by uuid NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid,
    CONSTRAINT ck_person_quarter_target_nonneg CHECK ((target_amount_lakhs >= (0)::numeric)),
    CONSTRAINT ck_person_quarter_target_planning_period CHECK (((planning_period)::text ~ '^\d{4}-Q[1-4]$'::text))
);


--
-- Name: person_quarter_target_brand; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.person_quarter_target_brand (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    target_id uuid NOT NULL,
    brand_id uuid NOT NULL,
    amount_lakhs numeric(15,2) NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid,
    CONSTRAINT ck_person_quarter_target_brand_nonneg CHECK ((amount_lakhs >= (0)::numeric))
);


--
-- Name: product; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.product (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    sbu_id uuid NOT NULL,
    name character varying(255) NOT NULL,
    description text,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    product_type character varying(20) DEFAULT 'NEW_EQUIPMENT'::character varying NOT NULL,
    brand_id uuid NOT NULL,
    model_id uuid NOT NULL,
    category_id uuid NOT NULL,
    full_price_lakhs numeric(15,2),
    rep_floor_lakhs numeric(15,2),
    area_manager_floor_lakhs numeric(15,2),
    ceo_floor_lakhs numeric(15,2),
    cost_lakhs numeric(15,2),
    CONSTRAINT ck_product_prices_non_negative CHECK ((((full_price_lakhs IS NULL) OR (full_price_lakhs >= (0)::numeric)) AND ((rep_floor_lakhs IS NULL) OR (rep_floor_lakhs >= (0)::numeric)) AND ((area_manager_floor_lakhs IS NULL) OR (area_manager_floor_lakhs >= (0)::numeric)) AND ((ceo_floor_lakhs IS NULL) OR (ceo_floor_lakhs >= (0)::numeric)) AND ((cost_lakhs IS NULL) OR (cost_lakhs >= (0)::numeric)))),
    CONSTRAINT ck_product_product_type CHECK (((product_type)::text = ANY ((ARRAY['NEW_EQUIPMENT'::character varying, 'REFURBISHED'::character varying, 'ACCESSORY'::character varying])::text[])))
);


--
-- Name: project; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.project (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    account_id uuid NOT NULL,
    owner_id uuid NOT NULL,
    name character varying(255) NOT NULL,
    status_id uuid NOT NULL,
    bid_submission_date date,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid
);


--
-- Name: project_status; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.project_status (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    status_code character varying(50) NOT NULL,
    status_name character varying(100) NOT NULL,
    is_active boolean DEFAULT true
);


--
-- Name: reminder; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.reminder (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    activity_id uuid NOT NULL,
    assigned_to_user_id uuid NOT NULL,
    due_date timestamp with time zone NOT NULL,
    reminder_text text NOT NULL,
    is_completed boolean DEFAULT false,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    closing_activity_id uuid
);


--
-- Name: role; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.role (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    role_name character varying(50) NOT NULL,
    description text
);


--
-- Name: sbu; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.sbu (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    name character varying(100) NOT NULL,
    description text,
    is_active boolean DEFAULT true
);


--
-- Name: sbu_seasonal_pattern; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.sbu_seasonal_pattern (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    sbu_id uuid NOT NULL,
    year integer NOT NULL,
    pct_jan_mar numeric(5,2) NOT NULL,
    pct_apr_jun numeric(5,2) NOT NULL,
    pct_jul_sep numeric(5,2) NOT NULL,
    pct_oct_dec numeric(5,2) NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid,
    CONSTRAINT ck_sbu_seasonal_pattern_pct CHECK (((pct_jan_mar >= (0)::numeric) AND (pct_apr_jun >= (0)::numeric) AND (pct_jul_sep >= (0)::numeric) AND (pct_oct_dec >= (0)::numeric) AND ((((pct_jan_mar + pct_apr_jun) + pct_jul_sep) + pct_oct_dec) = (100)::numeric)))
);


--
-- Name: split; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.split (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    opportunity_id uuid NOT NULL,
    user_id uuid NOT NULL,
    split_percentage numeric(5,2) NOT NULL,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    CONSTRAINT split_split_percentage_check CHECK (((split_percentage >= (0)::numeric) AND (split_percentage <= (100)::numeric)))
);


--
-- Name: stakeholder; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.stakeholder (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    account_id uuid NOT NULL,
    name character varying(255) NOT NULL,
    nps_score integer,
    sentiment character varying(50),
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    designation character varying(100),
    email character varying(255),
    phone character varying(50),
    whatsapp_number character varying(50),
    CONSTRAINT stakeholder_nps_score_check CHECK (((nps_score >= '-100'::integer) AND (nps_score <= 100)))
);


--
-- Name: target_plan; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.target_plan (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    user_id uuid NOT NULL,
    sbu_id uuid NOT NULL,
    planning_period character varying(10) NOT NULL,
    target_amount_lakhs numeric(15,2) NOT NULL,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    status character varying(20) DEFAULT 'PENDING_APPROVAL'::character varying NOT NULL,
    approved_by uuid,
    approved_at timestamp with time zone,
    decision_note text,
    change_note text,
    previous_approved_total_lakhs numeric(15,2),
    team_amount_lakhs numeric(15,2),
    CONSTRAINT ck_target_plan_status CHECK (((status)::text = ANY ((ARRAY['DRAFT'::character varying, 'PENDING_APPROVAL'::character varying, 'APPROVED'::character varying, 'REJECTED'::character varying])::text[]))),
    CONSTRAINT target_plan_planning_period_check CHECK (((planning_period)::text ~ '^\d{4}-Q[1-4]$'::text))
);


--
-- Name: target_plan_account; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.target_plan_account (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    target_plan_id uuid NOT NULL,
    account_id uuid NOT NULL,
    planned_amount_lakhs numeric(15,2) NOT NULL,
    visit_frequency character varying(20) NOT NULL,
    strategic_objective text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid,
    CONSTRAINT ck_target_plan_account_nonneg CHECK ((planned_amount_lakhs >= (0)::numeric)),
    CONSTRAINT ck_target_plan_account_visit_frequency CHECK (((visit_frequency)::text = ANY ((ARRAY['WEEKLY'::character varying, 'BI_WEEKLY'::character varying, 'MONTHLY'::character varying, 'QUARTERLY'::character varying, 'AS_NEEDED'::character varying])::text[])))
);


--
-- Name: target_plan_brand_split; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.target_plan_brand_split (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    target_plan_id uuid NOT NULL,
    brand_id uuid NOT NULL,
    split_amount_lakhs numeric(15,2) NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid,
    team_split_amount_lakhs numeric(15,2),
    CONSTRAINT ck_target_plan_brand_split_nonneg CHECK ((split_amount_lakhs >= (0)::numeric)),
    CONSTRAINT ck_target_plan_brand_split_team_range CHECK (((team_split_amount_lakhs >= (0)::numeric) AND (team_split_amount_lakhs <= split_amount_lakhs)))
);


--
-- Name: user_profile; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.user_profile (
    id uuid NOT NULL,
    sbu_id uuid,
    zone_id uuid,
    role_id uuid NOT NULL,
    display_name character varying(255) NOT NULL,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    created_by uuid,
    updated_by uuid,
    manager_id uuid
);


--
-- Name: user_zone; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.user_zone (
    user_id uuid NOT NULL,
    zone_id uuid NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by uuid,
    updated_by uuid
);


--
-- Name: vw_opportunities_with_value; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.vw_opportunities_with_value AS
 SELECT id,
    name,
    account_id,
    project_id,
    owner_id,
    stage_id,
    status_id,
    win_probability,
    lead_source_id,
    indicative_value,
    expected_closure_date,
    loss_reason_id,
    loss_notes,
    competitor_name,
    hold_reason_id,
    reactivation_date,
    demo_start_date,
    demo_end_date,
    po_number,
    created_at,
    updated_at,
    created_by,
    updated_by,
    COALESCE(( SELECT sum(opportunity_item.extended_value_lakhs) AS sum
           FROM public.opportunity_item
          WHERE (opportunity_item.opportunity_id = o.id)), indicative_value, (0)::numeric) AS effective_value_lakhs
   FROM public.opportunity o;


--
-- Name: work_handover; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.work_handover (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    from_user_id uuid NOT NULL,
    to_user_id uuid NOT NULL,
    done_by uuid NOT NULL,
    done_at timestamp with time zone DEFAULT now() NOT NULL,
    opportunity_count integer DEFAULT 0 NOT NULL,
    project_count integer DEFAULT 0 NOT NULL,
    marketing_lead_count integer DEFAULT 0 NOT NULL,
    next_action_count integer DEFAULT 0 NOT NULL,
    items jsonb NOT NULL,
    CONSTRAINT ck_work_handover_different_people CHECK ((from_user_id <> to_user_id))
);


--
-- Name: zone; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.zone (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    name character varying(100) NOT NULL,
    description text,
    is_active boolean DEFAULT true,
    parent_zone_id uuid,
    zone_level character varying(20)
);


--
-- Name: zone_closure; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.zone_closure (
    ancestor_zone_id uuid NOT NULL,
    descendant_zone_id uuid NOT NULL
);


--
-- Name: account account_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account
    ADD CONSTRAINT account_pkey PRIMARY KEY (id);


--
-- Name: activity_comment activity_comment_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity_comment
    ADD CONSTRAINT activity_comment_pkey PRIMARY KEY (id);


--
-- Name: activity activity_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity
    ADD CONSTRAINT activity_pkey PRIMARY KEY (id);


--
-- Name: activity_type_ref activity_type_ref_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity_type_ref
    ADD CONSTRAINT activity_type_ref_pkey PRIMARY KEY (code);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: audit_log audit_log_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_log
    ADD CONSTRAINT audit_log_pkey PRIMARY KEY (id);


--
-- Name: brand_annual_target brand_annual_target_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_annual_target
    ADD CONSTRAINT brand_annual_target_pkey PRIMARY KEY (id);


--
-- Name: brand brand_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand
    ADD CONSTRAINT brand_pkey PRIMARY KEY (id);


--
-- Name: brand_vendor_target brand_vendor_target_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_vendor_target
    ADD CONSTRAINT brand_vendor_target_pkey PRIMARY KEY (id);


--
-- Name: category category_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.category
    ADD CONSTRAINT category_pkey PRIMARY KEY (id);


--
-- Name: document document_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.document
    ADD CONSTRAINT document_pkey PRIMARY KEY (id);


--
-- Name: gate_override_reason gate_override_reason_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.gate_override_reason
    ADD CONSTRAINT gate_override_reason_pkey PRIMARY KEY (id);


--
-- Name: gate_override_reason gate_override_reason_reason_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.gate_override_reason
    ADD CONSTRAINT gate_override_reason_reason_code_key UNIQUE (reason_code);


--
-- Name: help_faq help_faq_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.help_faq
    ADD CONSTRAINT help_faq_pkey PRIMARY KEY (id);


--
-- Name: help_page help_page_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.help_page
    ADD CONSTRAINT help_page_pkey PRIMARY KEY (id);


--
-- Name: hold_reason hold_reason_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.hold_reason
    ADD CONSTRAINT hold_reason_pkey PRIMARY KEY (id);


--
-- Name: hold_reason hold_reason_reason_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.hold_reason
    ADD CONSTRAINT hold_reason_reason_code_key UNIQUE (reason_code);


--
-- Name: installed_asset installed_asset_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.installed_asset
    ADD CONSTRAINT installed_asset_pkey PRIMARY KEY (id);


--
-- Name: lead_source lead_source_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.lead_source
    ADD CONSTRAINT lead_source_name_key UNIQUE (name);


--
-- Name: lead_source lead_source_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.lead_source
    ADD CONSTRAINT lead_source_pkey PRIMARY KEY (id);


--
-- Name: loss_reason loss_reason_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.loss_reason
    ADD CONSTRAINT loss_reason_pkey PRIMARY KEY (id);


--
-- Name: loss_reason loss_reason_reason_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.loss_reason
    ADD CONSTRAINT loss_reason_reason_code_key UNIQUE (reason_code);


--
-- Name: marketing_lead_comment marketing_lead_comment_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead_comment
    ADD CONSTRAINT marketing_lead_comment_pkey PRIMARY KEY (id);


--
-- Name: marketing_lead marketing_lead_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead
    ADD CONSTRAINT marketing_lead_pkey PRIMARY KEY (id);


--
-- Name: model model_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.model
    ADD CONSTRAINT model_pkey PRIMARY KEY (id);


--
-- Name: notification notification_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notification
    ADD CONSTRAINT notification_pkey PRIMARY KEY (id);


--
-- Name: opportunity_item opportunity_item_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_item
    ADD CONSTRAINT opportunity_item_pkey PRIMARY KEY (id);


--
-- Name: opportunity_item opportunity_item_unique; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_item
    ADD CONSTRAINT opportunity_item_unique UNIQUE (opportunity_id, product_id, line_type);


--
-- Name: opportunity opportunity_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_pkey PRIMARY KEY (id);


--
-- Name: opportunity_stage opportunity_stage_display_order_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_stage
    ADD CONSTRAINT opportunity_stage_display_order_key UNIQUE (display_order);


--
-- Name: opportunity_stage opportunity_stage_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_stage
    ADD CONSTRAINT opportunity_stage_pkey PRIMARY KEY (id);


--
-- Name: opportunity_stage opportunity_stage_stage_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_stage
    ADD CONSTRAINT opportunity_stage_stage_code_key UNIQUE (stage_code);


--
-- Name: opportunity_stakeholder opportunity_stakeholder_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_stakeholder
    ADD CONSTRAINT opportunity_stakeholder_pkey PRIMARY KEY (opportunity_id, stakeholder_id);


--
-- Name: opportunity_status opportunity_status_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_status
    ADD CONSTRAINT opportunity_status_pkey PRIMARY KEY (id);


--
-- Name: opportunity_status opportunity_status_status_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_status
    ADD CONSTRAINT opportunity_status_status_code_key UNIQUE (status_code);


--
-- Name: person_quarter_target_brand person_quarter_target_brand_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target_brand
    ADD CONSTRAINT person_quarter_target_brand_pkey PRIMARY KEY (id);


--
-- Name: person_quarter_target person_quarter_target_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target
    ADD CONSTRAINT person_quarter_target_pkey PRIMARY KEY (id);


--
-- Name: product product_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_pkey PRIMARY KEY (id);


--
-- Name: project project_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project
    ADD CONSTRAINT project_pkey PRIMARY KEY (id);


--
-- Name: project_status project_status_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project_status
    ADD CONSTRAINT project_status_pkey PRIMARY KEY (id);


--
-- Name: project_status project_status_status_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project_status
    ADD CONSTRAINT project_status_status_code_key UNIQUE (status_code);


--
-- Name: reminder reminder_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reminder
    ADD CONSTRAINT reminder_pkey PRIMARY KEY (id);


--
-- Name: role role_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role
    ADD CONSTRAINT role_pkey PRIMARY KEY (id);


--
-- Name: role role_role_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role
    ADD CONSTRAINT role_role_name_key UNIQUE (role_name);


--
-- Name: sbu sbu_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sbu
    ADD CONSTRAINT sbu_name_key UNIQUE (name);


--
-- Name: sbu sbu_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sbu
    ADD CONSTRAINT sbu_pkey PRIMARY KEY (id);


--
-- Name: sbu_seasonal_pattern sbu_seasonal_pattern_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sbu_seasonal_pattern
    ADD CONSTRAINT sbu_seasonal_pattern_pkey PRIMARY KEY (id);


--
-- Name: split split_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.split
    ADD CONSTRAINT split_pkey PRIMARY KEY (id);


--
-- Name: split split_unique; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.split
    ADD CONSTRAINT split_unique UNIQUE (opportunity_id, user_id);


--
-- Name: stakeholder stakeholder_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.stakeholder
    ADD CONSTRAINT stakeholder_pkey PRIMARY KEY (id);


--
-- Name: target_plan_account target_plan_account_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_account
    ADD CONSTRAINT target_plan_account_pkey PRIMARY KEY (id);


--
-- Name: target_plan_brand_split target_plan_brand_split_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_brand_split
    ADD CONSTRAINT target_plan_brand_split_pkey PRIMARY KEY (id);


--
-- Name: target_plan target_plan_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan
    ADD CONSTRAINT target_plan_pkey PRIMARY KEY (id);


--
-- Name: target_plan target_plan_unique; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan
    ADD CONSTRAINT target_plan_unique UNIQUE (user_id, sbu_id, planning_period);


--
-- Name: brand_annual_target uq_brand_annual_target; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_annual_target
    ADD CONSTRAINT uq_brand_annual_target UNIQUE (brand_id, start_year);


--
-- Name: brand uq_brand_sbu_name; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand
    ADD CONSTRAINT uq_brand_sbu_name UNIQUE (sbu_id, name);


--
-- Name: brand_vendor_target uq_brand_vendor_target; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_vendor_target
    ADD CONSTRAINT uq_brand_vendor_target UNIQUE (brand_id, planning_period);


--
-- Name: category uq_category_sbu_name; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.category
    ADD CONSTRAINT uq_category_sbu_name UNIQUE (sbu_id, name);


--
-- Name: help_page uq_help_page_view_id; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.help_page
    ADD CONSTRAINT uq_help_page_view_id UNIQUE (view_id);


--
-- Name: model uq_model_brand_name; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.model
    ADD CONSTRAINT uq_model_brand_name UNIQUE (brand_id, name);


--
-- Name: person_quarter_target uq_person_quarter_target; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target
    ADD CONSTRAINT uq_person_quarter_target UNIQUE (user_id, sbu_id, planning_period);


--
-- Name: person_quarter_target_brand uq_person_quarter_target_brand; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target_brand
    ADD CONSTRAINT uq_person_quarter_target_brand UNIQUE (target_id, brand_id);


--
-- Name: sbu_seasonal_pattern uq_sbu_seasonal_pattern; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sbu_seasonal_pattern
    ADD CONSTRAINT uq_sbu_seasonal_pattern UNIQUE (sbu_id, year);


--
-- Name: target_plan_account uq_target_plan_account; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_account
    ADD CONSTRAINT uq_target_plan_account UNIQUE (target_plan_id, account_id);


--
-- Name: target_plan_brand_split uq_target_plan_brand_split; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_brand_split
    ADD CONSTRAINT uq_target_plan_brand_split UNIQUE (target_plan_id, brand_id);


--
-- Name: zone uq_zone_parent_name; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.zone
    ADD CONSTRAINT uq_zone_parent_name UNIQUE (parent_zone_id, name);


--
-- Name: user_profile user_profile_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_pkey PRIMARY KEY (id);


--
-- Name: user_zone user_zone_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_zone
    ADD CONSTRAINT user_zone_pkey PRIMARY KEY (user_id, zone_id);


--
-- Name: work_handover work_handover_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.work_handover
    ADD CONSTRAINT work_handover_pkey PRIMARY KEY (id);


--
-- Name: zone_closure zone_closure_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.zone_closure
    ADD CONSTRAINT zone_closure_pkey PRIMARY KEY (ancestor_zone_id, descendant_zone_id);


--
-- Name: zone zone_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.zone
    ADD CONSTRAINT zone_pkey PRIMARY KEY (id);


--
-- Name: idx_account_name_trgm; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_account_name_trgm ON public.account USING gin (name public.gin_trgm_ops);


--
-- Name: idx_account_zone_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_account_zone_id ON public.account USING btree (zone_id);


--
-- Name: idx_activity_account_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_activity_account_id ON public.activity USING btree (account_id);


--
-- Name: idx_activity_activity_date; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_activity_activity_date ON public.activity USING btree (activity_date);


--
-- Name: idx_activity_comment_activity_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_activity_comment_activity_id ON public.activity_comment USING btree (activity_id);


--
-- Name: idx_activity_opportunity_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_activity_opportunity_id ON public.activity USING btree (opportunity_id);


--
-- Name: idx_activity_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_activity_user_id ON public.activity USING btree (user_id);


--
-- Name: idx_audit_log_changed_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_audit_log_changed_at ON public.audit_log USING btree (changed_at);


--
-- Name: idx_audit_log_table_record; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_audit_log_table_record ON public.audit_log USING btree (table_name, record_id, changed_at DESC);


--
-- Name: idx_document_account_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_document_account_id ON public.document USING btree (account_id);


--
-- Name: idx_document_opportunity_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_document_opportunity_id ON public.document USING btree (opportunity_id);


--
-- Name: idx_installed_asset_account_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_installed_asset_account_id ON public.installed_asset USING btree (account_id);


--
-- Name: idx_marketing_lead_assigned_pending; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_marketing_lead_assigned_pending ON public.marketing_lead USING btree (assigned_to_user_id) WHERE ((status)::text = 'NEW'::text);


--
-- Name: idx_marketing_lead_assigned_to_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_marketing_lead_assigned_to_user_id ON public.marketing_lead USING btree (assigned_to_user_id);


--
-- Name: idx_marketing_lead_comment_marketing_lead_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_marketing_lead_comment_marketing_lead_id ON public.marketing_lead_comment USING btree (marketing_lead_id);


--
-- Name: idx_notification_recipient_unread; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_notification_recipient_unread ON public.notification USING btree (recipient_user_id) WHERE (read_at IS NULL);


--
-- Name: idx_notification_recipient_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_notification_recipient_user_id ON public.notification USING btree (recipient_user_id);


--
-- Name: idx_opportunity_account_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_opportunity_account_id ON public.opportunity USING btree (account_id);


--
-- Name: idx_opportunity_expected_closure_date; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_opportunity_expected_closure_date ON public.opportunity USING btree (expected_closure_date);


--
-- Name: idx_opportunity_name_trgm; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_opportunity_name_trgm ON public.opportunity USING gin (name public.gin_trgm_ops);


--
-- Name: idx_opportunity_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_opportunity_owner_id ON public.opportunity USING btree (owner_id);


--
-- Name: idx_opportunity_sbu_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_opportunity_sbu_id ON public.opportunity USING btree (sbu_id);


--
-- Name: idx_opportunity_stage_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_opportunity_stage_id ON public.opportunity USING btree (stage_id);


--
-- Name: idx_opportunity_stakeholder_stakeholder_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_opportunity_stakeholder_stakeholder_id ON public.opportunity_stakeholder USING btree (stakeholder_id);


--
-- Name: idx_opportunity_status_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_opportunity_status_id ON public.opportunity USING btree (status_id);


--
-- Name: idx_product_name_trgm; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_product_name_trgm ON public.product USING gin (name public.gin_trgm_ops);


--
-- Name: idx_project_account_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_project_account_id ON public.project USING btree (account_id);


--
-- Name: idx_project_name_trgm; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_project_name_trgm ON public.project USING gin (name public.gin_trgm_ops);


--
-- Name: idx_project_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_project_owner_id ON public.project USING btree (owner_id);


--
-- Name: idx_reminder_activity_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_reminder_activity_id ON public.reminder USING btree (activity_id);


--
-- Name: idx_reminder_assigned_to_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_reminder_assigned_to_user_id ON public.reminder USING btree (assigned_to_user_id);


--
-- Name: idx_reminder_closing_activity_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_reminder_closing_activity_id ON public.reminder USING btree (closing_activity_id);


--
-- Name: idx_reminder_due_date; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_reminder_due_date ON public.reminder USING btree (due_date);


--
-- Name: idx_stakeholder_account_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_stakeholder_account_id ON public.stakeholder USING btree (account_id);


--
-- Name: idx_user_profile_manager_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_user_profile_manager_id ON public.user_profile USING btree (manager_id);


--
-- Name: idx_user_zone_zone_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_user_zone_zone_id ON public.user_zone USING btree (zone_id);


--
-- Name: idx_work_handover_from_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_work_handover_from_user_id ON public.work_handover USING btree (from_user_id, done_at);


--
-- Name: idx_work_handover_to_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_work_handover_to_user_id ON public.work_handover USING btree (to_user_id, done_at);


--
-- Name: idx_zone_closure_descendant; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_zone_closure_descendant ON public.zone_closure USING btree (descendant_zone_id);


--
-- Name: idx_zone_name_trgm; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_zone_name_trgm ON public.zone USING gin (name public.gin_trgm_ops);


--
-- Name: ix_brand_sbu_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_brand_sbu_id ON public.brand USING btree (sbu_id);


--
-- Name: ix_category_sbu_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_category_sbu_id ON public.category USING btree (sbu_id);


--
-- Name: ix_model_brand_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_model_brand_id ON public.model USING btree (brand_id);


--
-- Name: ix_model_category_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_model_category_id ON public.model USING btree (category_id);


--
-- Name: ix_model_sbu_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_model_sbu_id ON public.model USING btree (sbu_id);


--
-- Name: ix_person_quarter_target_brand_target_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_person_quarter_target_brand_target_id ON public.person_quarter_target_brand USING btree (target_id);


--
-- Name: ix_product_sbu_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_product_sbu_id ON public.product USING btree (sbu_id);


--
-- Name: ix_target_plan_account_account_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_target_plan_account_account_id ON public.target_plan_account USING btree (account_id);


--
-- Name: ix_target_plan_account_target_plan_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_target_plan_account_target_plan_id ON public.target_plan_account USING btree (target_plan_id);


--
-- Name: ix_target_plan_brand_split_target_plan_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_target_plan_brand_split_target_plan_id ON public.target_plan_brand_split USING btree (target_plan_id);


--
-- Name: uq_product_model_id_active; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_product_model_id_active ON public.product USING btree (model_id) WHERE (is_active = true);


--
-- Name: uq_zone_root_name; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_zone_root_name ON public.zone USING btree (name) WHERE (parent_zone_id IS NULL);


--
-- Name: activity trg_activity_account_required; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_activity_account_required BEFORE INSERT OR UPDATE ON public.activity FOR EACH ROW EXECUTE FUNCTION public.trg_activity_account_required_fn();


--
-- Name: account trg_audit_account; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_account AFTER DELETE OR UPDATE ON public.account FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: brand trg_audit_brand; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_brand AFTER DELETE OR UPDATE ON public.brand FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: brand_annual_target trg_audit_brand_annual_target; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_brand_annual_target AFTER DELETE OR UPDATE ON public.brand_annual_target FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: category trg_audit_category; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_category AFTER DELETE OR UPDATE ON public.category FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: document trg_audit_document; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_document AFTER INSERT OR DELETE OR UPDATE ON public.document FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change('account,project,opportunity,product', 'account_id,project_id,opportunity_id,product_id');


--
-- Name: help_faq trg_audit_help_faq; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_help_faq AFTER INSERT OR DELETE OR UPDATE ON public.help_faq FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: help_page trg_audit_help_page; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_help_page AFTER INSERT OR DELETE OR UPDATE ON public.help_page FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: installed_asset trg_audit_installed_asset; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_installed_asset AFTER DELETE OR UPDATE ON public.installed_asset FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: marketing_lead trg_audit_marketing_lead; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_marketing_lead AFTER DELETE OR UPDATE ON public.marketing_lead FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: model trg_audit_model; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_model AFTER DELETE OR UPDATE ON public.model FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: opportunity trg_audit_opportunity; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_opportunity AFTER DELETE OR UPDATE ON public.opportunity FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: opportunity_item trg_audit_opportunity_item; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_opportunity_item AFTER INSERT OR DELETE OR UPDATE ON public.opportunity_item FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change('opportunity', 'opportunity_id');


--
-- Name: opportunity_stakeholder trg_audit_opportunity_stakeholder; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_opportunity_stakeholder AFTER INSERT OR DELETE OR UPDATE ON public.opportunity_stakeholder FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change('opportunity', 'opportunity_id');


--
-- Name: person_quarter_target trg_audit_person_quarter_target; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_person_quarter_target AFTER DELETE OR UPDATE ON public.person_quarter_target FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: person_quarter_target_brand trg_audit_person_quarter_target_brand; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_person_quarter_target_brand AFTER INSERT OR DELETE OR UPDATE ON public.person_quarter_target_brand FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change('person_quarter_target', 'target_id');


--
-- Name: product trg_audit_product; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_product AFTER DELETE OR UPDATE ON public.product FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: project trg_audit_project; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_project AFTER DELETE OR UPDATE ON public.project FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: sbu_seasonal_pattern trg_audit_sbu_seasonal_pattern; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_sbu_seasonal_pattern AFTER DELETE OR UPDATE ON public.sbu_seasonal_pattern FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: split trg_audit_split; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_split AFTER INSERT OR DELETE OR UPDATE ON public.split FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change('opportunity', 'opportunity_id');


--
-- Name: stakeholder trg_audit_stakeholder; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_stakeholder AFTER DELETE OR UPDATE ON public.stakeholder FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: target_plan trg_audit_target_plan; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_target_plan AFTER DELETE OR UPDATE ON public.target_plan FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: target_plan_account trg_audit_target_plan_account; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_target_plan_account AFTER INSERT OR DELETE OR UPDATE ON public.target_plan_account FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change('target_plan', 'target_plan_id');


--
-- Name: target_plan_brand_split trg_audit_target_plan_brand_split; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_target_plan_brand_split AFTER INSERT OR DELETE OR UPDATE ON public.target_plan_brand_split FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change('target_plan', 'target_plan_id');


--
-- Name: user_profile trg_audit_user_profile; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_user_profile AFTER DELETE OR UPDATE ON public.user_profile FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: user_zone trg_audit_user_zone; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_user_zone AFTER INSERT OR DELETE OR UPDATE ON public.user_zone FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change('user_profile', 'user_id');


--
-- Name: work_handover trg_audit_work_handover; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_work_handover AFTER INSERT ON public.work_handover FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: zone trg_audit_zone; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_zone AFTER DELETE OR UPDATE ON public.zone FOR EACH ROW EXECUTE FUNCTION public.audit_log_row_change();


--
-- Name: model trg_model_sync_sbu; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_model_sync_sbu BEFORE INSERT OR UPDATE OF brand_id ON public.model FOR EACH ROW EXECUTE FUNCTION public.trg_model_sync_sbu_fn();


--
-- Name: product trg_product_sync_brand_category_name; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_product_sync_brand_category_name BEFORE INSERT OR UPDATE OF model_id, sbu_id ON public.product FOR EACH ROW EXECUTE FUNCTION public.trg_product_sync_brand_category_name_fn();


--
-- Name: account trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.account FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: brand_annual_target trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.brand_annual_target FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: brand_vendor_target trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.brand_vendor_target FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: help_faq trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.help_faq FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: help_page trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.help_page FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: installed_asset trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.installed_asset FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: opportunity trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.opportunity FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: opportunity_item trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.opportunity_item FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: opportunity_stakeholder trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.opportunity_stakeholder FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: person_quarter_target trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.person_quarter_target FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: person_quarter_target_brand trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.person_quarter_target_brand FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: product trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.product FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: project trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.project FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: reminder trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.reminder FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: sbu_seasonal_pattern trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.sbu_seasonal_pattern FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: split trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.split FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: stakeholder trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.stakeholder FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: target_plan trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.target_plan FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: target_plan_account trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.target_plan_account FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: target_plan_brand_split trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.target_plan_brand_split FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: user_profile trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.user_profile FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: user_zone trg_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_updated_at BEFORE UPDATE ON public.user_zone FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();


--
-- Name: account account_business_potential_set_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account
    ADD CONSTRAINT account_business_potential_set_by_fkey FOREIGN KEY (business_potential_set_by) REFERENCES public.user_profile(id);


--
-- Name: account account_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account
    ADD CONSTRAINT account_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: account account_parent_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account
    ADD CONSTRAINT account_parent_account_id_fkey FOREIGN KEY (parent_account_id) REFERENCES public.account(id);


--
-- Name: account account_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account
    ADD CONSTRAINT account_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: account account_zone_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account
    ADD CONSTRAINT account_zone_id_fkey FOREIGN KEY (zone_id) REFERENCES public.zone(id);


--
-- Name: activity activity_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity
    ADD CONSTRAINT activity_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.account(id);


--
-- Name: activity_comment activity_comment_activity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity_comment
    ADD CONSTRAINT activity_comment_activity_id_fkey FOREIGN KEY (activity_id) REFERENCES public.activity(id);


--
-- Name: activity_comment activity_comment_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity_comment
    ADD CONSTRAINT activity_comment_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: activity activity_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity
    ADD CONSTRAINT activity_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: activity activity_opportunity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity
    ADD CONSTRAINT activity_opportunity_id_fkey FOREIGN KEY (opportunity_id) REFERENCES public.opportunity(id);


--
-- Name: activity activity_project_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity
    ADD CONSTRAINT activity_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.project(id);


--
-- Name: activity activity_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity
    ADD CONSTRAINT activity_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.user_profile(id);


--
-- Name: audit_log audit_log_changed_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_log
    ADD CONSTRAINT audit_log_changed_by_fkey FOREIGN KEY (changed_by) REFERENCES public.user_profile(id);


--
-- Name: brand_annual_target brand_annual_target_brand_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_annual_target
    ADD CONSTRAINT brand_annual_target_brand_id_fkey FOREIGN KEY (brand_id) REFERENCES public.brand(id);


--
-- Name: brand_annual_target brand_annual_target_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_annual_target
    ADD CONSTRAINT brand_annual_target_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: brand_annual_target brand_annual_target_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_annual_target
    ADD CONSTRAINT brand_annual_target_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: brand brand_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand
    ADD CONSTRAINT brand_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: brand_vendor_target brand_vendor_target_brand_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_vendor_target
    ADD CONSTRAINT brand_vendor_target_brand_id_fkey FOREIGN KEY (brand_id) REFERENCES public.brand(id);


--
-- Name: brand_vendor_target brand_vendor_target_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_vendor_target
    ADD CONSTRAINT brand_vendor_target_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: brand_vendor_target brand_vendor_target_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brand_vendor_target
    ADD CONSTRAINT brand_vendor_target_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: category category_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.category
    ADD CONSTRAINT category_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: document document_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.document
    ADD CONSTRAINT document_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.account(id);


--
-- Name: document document_opportunity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.document
    ADD CONSTRAINT document_opportunity_id_fkey FOREIGN KEY (opportunity_id) REFERENCES public.opportunity(id);


--
-- Name: document document_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.document
    ADD CONSTRAINT document_product_id_fkey FOREIGN KEY (product_id) REFERENCES public.product(id);


--
-- Name: document document_project_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.document
    ADD CONSTRAINT document_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.project(id);


--
-- Name: document document_uploaded_by_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.document
    ADD CONSTRAINT document_uploaded_by_user_id_fkey FOREIGN KEY (uploaded_by_user_id) REFERENCES public.user_profile(id);


--
-- Name: activity fk_activity_activity_type; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activity
    ADD CONSTRAINT fk_activity_activity_type FOREIGN KEY (activity_type) REFERENCES public.activity_type_ref(code);


--
-- Name: help_faq help_faq_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.help_faq
    ADD CONSTRAINT help_faq_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: help_faq help_faq_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.help_faq
    ADD CONSTRAINT help_faq_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: help_page help_page_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.help_page
    ADD CONSTRAINT help_page_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: help_page help_page_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.help_page
    ADD CONSTRAINT help_page_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: installed_asset installed_asset_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.installed_asset
    ADD CONSTRAINT installed_asset_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.account(id);


--
-- Name: installed_asset installed_asset_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.installed_asset
    ADD CONSTRAINT installed_asset_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: installed_asset installed_asset_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.installed_asset
    ADD CONSTRAINT installed_asset_product_id_fkey FOREIGN KEY (product_id) REFERENCES public.product(id);


--
-- Name: installed_asset installed_asset_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.installed_asset
    ADD CONSTRAINT installed_asset_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: marketing_lead marketing_lead_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead
    ADD CONSTRAINT marketing_lead_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.account(id);


--
-- Name: marketing_lead marketing_lead_assigned_to_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead
    ADD CONSTRAINT marketing_lead_assigned_to_user_id_fkey FOREIGN KEY (assigned_to_user_id) REFERENCES public.user_profile(id);


--
-- Name: marketing_lead_comment marketing_lead_comment_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead_comment
    ADD CONSTRAINT marketing_lead_comment_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: marketing_lead_comment marketing_lead_comment_marketing_lead_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead_comment
    ADD CONSTRAINT marketing_lead_comment_marketing_lead_id_fkey FOREIGN KEY (marketing_lead_id) REFERENCES public.marketing_lead(id);


--
-- Name: marketing_lead marketing_lead_converted_opportunity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead
    ADD CONSTRAINT marketing_lead_converted_opportunity_id_fkey FOREIGN KEY (converted_opportunity_id) REFERENCES public.opportunity(id);


--
-- Name: marketing_lead marketing_lead_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead
    ADD CONSTRAINT marketing_lead_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: marketing_lead marketing_lead_lead_source_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead
    ADD CONSTRAINT marketing_lead_lead_source_id_fkey FOREIGN KEY (lead_source_id) REFERENCES public.lead_source(id);


--
-- Name: marketing_lead marketing_lead_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead
    ADD CONSTRAINT marketing_lead_product_id_fkey FOREIGN KEY (product_id) REFERENCES public.product(id);


--
-- Name: marketing_lead marketing_lead_reviewed_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead
    ADD CONSTRAINT marketing_lead_reviewed_by_fkey FOREIGN KEY (reviewed_by) REFERENCES public.user_profile(id);


--
-- Name: marketing_lead marketing_lead_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.marketing_lead
    ADD CONSTRAINT marketing_lead_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: model model_brand_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.model
    ADD CONSTRAINT model_brand_id_fkey FOREIGN KEY (brand_id) REFERENCES public.brand(id);


--
-- Name: model model_category_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.model
    ADD CONSTRAINT model_category_id_fkey FOREIGN KEY (category_id) REFERENCES public.category(id);


--
-- Name: model model_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.model
    ADD CONSTRAINT model_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: notification notification_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notification
    ADD CONSTRAINT notification_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: notification notification_recipient_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notification
    ADD CONSTRAINT notification_recipient_user_id_fkey FOREIGN KEY (recipient_user_id) REFERENCES public.user_profile(id);


--
-- Name: opportunity opportunity_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.account(id);


--
-- Name: opportunity opportunity_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: opportunity opportunity_full_payment_confirmed_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_full_payment_confirmed_by_fkey FOREIGN KEY (full_payment_confirmed_by) REFERENCES public.user_profile(id);


--
-- Name: opportunity opportunity_gate_override_approver_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_gate_override_approver_id_fkey FOREIGN KEY (gate_override_approver_id) REFERENCES public.user_profile(id);


--
-- Name: opportunity opportunity_gate_override_reason_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_gate_override_reason_id_fkey FOREIGN KEY (gate_override_reason_id) REFERENCES public.gate_override_reason(id);


--
-- Name: opportunity opportunity_gate_override_set_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_gate_override_set_by_fkey FOREIGN KEY (gate_override_set_by) REFERENCES public.user_profile(id);


--
-- Name: opportunity opportunity_hold_reason_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_hold_reason_id_fkey FOREIGN KEY (hold_reason_id) REFERENCES public.hold_reason(id);


--
-- Name: opportunity_item opportunity_item_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_item
    ADD CONSTRAINT opportunity_item_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: opportunity_item opportunity_item_opportunity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_item
    ADD CONSTRAINT opportunity_item_opportunity_id_fkey FOREIGN KEY (opportunity_id) REFERENCES public.opportunity(id);


--
-- Name: opportunity_item opportunity_item_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_item
    ADD CONSTRAINT opportunity_item_product_id_fkey FOREIGN KEY (product_id) REFERENCES public.product(id);


--
-- Name: opportunity_item opportunity_item_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_item
    ADD CONSTRAINT opportunity_item_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: opportunity opportunity_lead_source_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_lead_source_id_fkey FOREIGN KEY (lead_source_id) REFERENCES public.lead_source(id);


--
-- Name: opportunity opportunity_loss_reason_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_loss_reason_id_fkey FOREIGN KEY (loss_reason_id) REFERENCES public.loss_reason(id);


--
-- Name: opportunity opportunity_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.user_profile(id);


--
-- Name: opportunity opportunity_project_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.project(id);


--
-- Name: opportunity opportunity_referred_by_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_referred_by_user_id_fkey FOREIGN KEY (referred_by_user_id) REFERENCES public.user_profile(id);


--
-- Name: opportunity opportunity_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: opportunity opportunity_stage_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_stage_id_fkey FOREIGN KEY (stage_id) REFERENCES public.opportunity_stage(id);


--
-- Name: opportunity_stakeholder opportunity_stakeholder_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_stakeholder
    ADD CONSTRAINT opportunity_stakeholder_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: opportunity_stakeholder opportunity_stakeholder_opportunity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_stakeholder
    ADD CONSTRAINT opportunity_stakeholder_opportunity_id_fkey FOREIGN KEY (opportunity_id) REFERENCES public.opportunity(id);


--
-- Name: opportunity_stakeholder opportunity_stakeholder_stakeholder_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_stakeholder
    ADD CONSTRAINT opportunity_stakeholder_stakeholder_id_fkey FOREIGN KEY (stakeholder_id) REFERENCES public.stakeholder(id);


--
-- Name: opportunity_stakeholder opportunity_stakeholder_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity_stakeholder
    ADD CONSTRAINT opportunity_stakeholder_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: opportunity opportunity_status_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_status_id_fkey FOREIGN KEY (status_id) REFERENCES public.opportunity_status(id);


--
-- Name: opportunity opportunity_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.opportunity
    ADD CONSTRAINT opportunity_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: person_quarter_target_brand person_quarter_target_brand_brand_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target_brand
    ADD CONSTRAINT person_quarter_target_brand_brand_id_fkey FOREIGN KEY (brand_id) REFERENCES public.brand(id);


--
-- Name: person_quarter_target_brand person_quarter_target_brand_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target_brand
    ADD CONSTRAINT person_quarter_target_brand_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: person_quarter_target_brand person_quarter_target_brand_target_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target_brand
    ADD CONSTRAINT person_quarter_target_brand_target_id_fkey FOREIGN KEY (target_id) REFERENCES public.person_quarter_target(id) ON DELETE CASCADE;


--
-- Name: person_quarter_target_brand person_quarter_target_brand_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target_brand
    ADD CONSTRAINT person_quarter_target_brand_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: person_quarter_target person_quarter_target_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target
    ADD CONSTRAINT person_quarter_target_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: person_quarter_target person_quarter_target_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target
    ADD CONSTRAINT person_quarter_target_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: person_quarter_target person_quarter_target_set_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target
    ADD CONSTRAINT person_quarter_target_set_by_fkey FOREIGN KEY (set_by) REFERENCES public.user_profile(id);


--
-- Name: person_quarter_target person_quarter_target_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target
    ADD CONSTRAINT person_quarter_target_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: person_quarter_target person_quarter_target_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.person_quarter_target
    ADD CONSTRAINT person_quarter_target_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.user_profile(id);


--
-- Name: product product_brand_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_brand_id_fkey FOREIGN KEY (brand_id) REFERENCES public.brand(id);


--
-- Name: product product_category_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_category_id_fkey FOREIGN KEY (category_id) REFERENCES public.category(id);


--
-- Name: product product_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: product product_model_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_model_id_fkey FOREIGN KEY (model_id) REFERENCES public.model(id);


--
-- Name: product product_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: product product_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: project project_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project
    ADD CONSTRAINT project_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.account(id);


--
-- Name: project project_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project
    ADD CONSTRAINT project_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: project project_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project
    ADD CONSTRAINT project_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.user_profile(id);


--
-- Name: project project_status_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project
    ADD CONSTRAINT project_status_id_fkey FOREIGN KEY (status_id) REFERENCES public.project_status(id);


--
-- Name: project project_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project
    ADD CONSTRAINT project_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: reminder reminder_activity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reminder
    ADD CONSTRAINT reminder_activity_id_fkey FOREIGN KEY (activity_id) REFERENCES public.activity(id);


--
-- Name: reminder reminder_assigned_to_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reminder
    ADD CONSTRAINT reminder_assigned_to_user_id_fkey FOREIGN KEY (assigned_to_user_id) REFERENCES public.user_profile(id);


--
-- Name: reminder reminder_closing_activity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reminder
    ADD CONSTRAINT reminder_closing_activity_id_fkey FOREIGN KEY (closing_activity_id) REFERENCES public.activity(id);


--
-- Name: reminder reminder_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reminder
    ADD CONSTRAINT reminder_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: reminder reminder_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reminder
    ADD CONSTRAINT reminder_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: sbu_seasonal_pattern sbu_seasonal_pattern_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sbu_seasonal_pattern
    ADD CONSTRAINT sbu_seasonal_pattern_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: sbu_seasonal_pattern sbu_seasonal_pattern_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sbu_seasonal_pattern
    ADD CONSTRAINT sbu_seasonal_pattern_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: sbu_seasonal_pattern sbu_seasonal_pattern_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sbu_seasonal_pattern
    ADD CONSTRAINT sbu_seasonal_pattern_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: split split_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.split
    ADD CONSTRAINT split_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: split split_opportunity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.split
    ADD CONSTRAINT split_opportunity_id_fkey FOREIGN KEY (opportunity_id) REFERENCES public.opportunity(id);


--
-- Name: split split_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.split
    ADD CONSTRAINT split_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: split split_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.split
    ADD CONSTRAINT split_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.user_profile(id);


--
-- Name: stakeholder stakeholder_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.stakeholder
    ADD CONSTRAINT stakeholder_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.account(id);


--
-- Name: stakeholder stakeholder_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.stakeholder
    ADD CONSTRAINT stakeholder_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: stakeholder stakeholder_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.stakeholder
    ADD CONSTRAINT stakeholder_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: target_plan_account target_plan_account_account_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_account
    ADD CONSTRAINT target_plan_account_account_id_fkey FOREIGN KEY (account_id) REFERENCES public.account(id);


--
-- Name: target_plan_account target_plan_account_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_account
    ADD CONSTRAINT target_plan_account_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: target_plan_account target_plan_account_target_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_account
    ADD CONSTRAINT target_plan_account_target_plan_id_fkey FOREIGN KEY (target_plan_id) REFERENCES public.target_plan(id) ON DELETE CASCADE;


--
-- Name: target_plan_account target_plan_account_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_account
    ADD CONSTRAINT target_plan_account_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: target_plan target_plan_approved_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan
    ADD CONSTRAINT target_plan_approved_by_fkey FOREIGN KEY (approved_by) REFERENCES public.user_profile(id);


--
-- Name: target_plan_brand_split target_plan_brand_split_brand_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_brand_split
    ADD CONSTRAINT target_plan_brand_split_brand_id_fkey FOREIGN KEY (brand_id) REFERENCES public.brand(id);


--
-- Name: target_plan_brand_split target_plan_brand_split_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_brand_split
    ADD CONSTRAINT target_plan_brand_split_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: target_plan_brand_split target_plan_brand_split_target_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_brand_split
    ADD CONSTRAINT target_plan_brand_split_target_plan_id_fkey FOREIGN KEY (target_plan_id) REFERENCES public.target_plan(id) ON DELETE CASCADE;


--
-- Name: target_plan_brand_split target_plan_brand_split_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan_brand_split
    ADD CONSTRAINT target_plan_brand_split_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: target_plan target_plan_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan
    ADD CONSTRAINT target_plan_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: target_plan target_plan_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan
    ADD CONSTRAINT target_plan_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: target_plan target_plan_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan
    ADD CONSTRAINT target_plan_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: target_plan target_plan_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.target_plan
    ADD CONSTRAINT target_plan_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.user_profile(id);


--
-- Name: user_profile user_profile_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: user_profile user_profile_manager_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_manager_id_fkey FOREIGN KEY (manager_id) REFERENCES public.user_profile(id);


--
-- Name: user_profile user_profile_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.role(id);


--
-- Name: user_profile user_profile_sbu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_sbu_id_fkey FOREIGN KEY (sbu_id) REFERENCES public.sbu(id);


--
-- Name: user_profile user_profile_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: user_profile user_profile_zone_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_zone_id_fkey FOREIGN KEY (zone_id) REFERENCES public.zone(id);


--
-- Name: user_zone user_zone_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_zone
    ADD CONSTRAINT user_zone_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.user_profile(id);


--
-- Name: user_zone user_zone_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_zone
    ADD CONSTRAINT user_zone_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.user_profile(id);


--
-- Name: user_zone user_zone_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_zone
    ADD CONSTRAINT user_zone_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.user_profile(id);


--
-- Name: user_zone user_zone_zone_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_zone
    ADD CONSTRAINT user_zone_zone_id_fkey FOREIGN KEY (zone_id) REFERENCES public.zone(id);


--
-- Name: work_handover work_handover_done_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.work_handover
    ADD CONSTRAINT work_handover_done_by_fkey FOREIGN KEY (done_by) REFERENCES public.user_profile(id);


--
-- Name: work_handover work_handover_from_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.work_handover
    ADD CONSTRAINT work_handover_from_user_id_fkey FOREIGN KEY (from_user_id) REFERENCES public.user_profile(id);


--
-- Name: work_handover work_handover_to_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.work_handover
    ADD CONSTRAINT work_handover_to_user_id_fkey FOREIGN KEY (to_user_id) REFERENCES public.user_profile(id);


--
-- Name: zone_closure zone_closure_ancestor_zone_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.zone_closure
    ADD CONSTRAINT zone_closure_ancestor_zone_id_fkey FOREIGN KEY (ancestor_zone_id) REFERENCES public.zone(id);


--
-- Name: zone_closure zone_closure_descendant_zone_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.zone_closure
    ADD CONSTRAINT zone_closure_descendant_zone_id_fkey FOREIGN KEY (descendant_zone_id) REFERENCES public.zone(id);


--
-- Name: zone zone_parent_zone_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.zone
    ADD CONSTRAINT zone_parent_zone_id_fkey FOREIGN KEY (parent_zone_id) REFERENCES public.zone(id);


--
-- Name: activity; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.activity ENABLE ROW LEVEL SECURITY;

--
-- Name: activity_comment; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.activity_comment ENABLE ROW LEVEL SECURITY;

--
-- Name: activity_comment activity_comment_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY activity_comment_insert ON public.activity_comment FOR INSERT WITH CHECK (((activity_id IN ( SELECT activity.id
   FROM public.activity)) AND (created_by = public.cabio_app_uid())));


--
-- Name: activity_comment activity_comment_select; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY activity_comment_select ON public.activity_comment FOR SELECT USING ((activity_id IN ( SELECT activity.id
   FROM public.activity)));


--
-- Name: activity activity_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY activity_insert ON public.activity FOR INSERT WITH CHECK (((opportunity_id IS NULL) OR ((account_id IS NOT NULL) AND public.cabio_app_opportunity_in_account(opportunity_id, account_id)) OR public.cabio_app_has_split(opportunity_id) OR public.cabio_app_assigned_reminder(opportunity_id) OR ((opportunity_id IN ( SELECT opportunity.id
   FROM public.opportunity)) AND (NOT (((public.cabio_app_role_name() = 'Area Manager'::text) AND (public.cabio_app_user_role_name(user_id) = ANY (ARRAY['SBU Manager'::text, 'General Manager'::text, 'Admin'::text]))) OR ((public.cabio_app_role_name() = 'SBU Manager'::text) AND (public.cabio_app_user_role_name(user_id) = ANY (ARRAY['General Manager'::text, 'Admin'::text]))))))));


--
-- Name: activity activity_select; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY activity_select ON public.activity FOR SELECT USING (((((activity_type)::text <> 'MANAGER_NOTE'::text) AND ((opportunity_id IS NULL) OR (user_id = public.cabio_app_uid()) OR public.cabio_app_has_split(opportunity_id) OR public.cabio_app_assigned_reminder(opportunity_id) OR ((opportunity_id IN ( SELECT opportunity.id
   FROM public.opportunity)) AND (NOT (((public.cabio_app_role_name() = 'Area Manager'::text) AND (public.cabio_app_user_role_name(user_id) = ANY (ARRAY['SBU Manager'::text, 'General Manager'::text, 'Admin'::text]))) OR ((public.cabio_app_role_name() = 'SBU Manager'::text) AND (public.cabio_app_user_role_name(user_id) = ANY (ARRAY['General Manager'::text, 'Admin'::text])))))))) OR (((activity_type)::text = 'MANAGER_NOTE'::text) AND ((user_id = public.cabio_app_uid()) OR (created_by = public.cabio_app_uid()) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR ((NOT (((public.cabio_app_role_name() = 'Area Manager'::text) AND (public.cabio_app_user_role_name(user_id) = ANY (ARRAY['SBU Manager'::text, 'General Manager'::text, 'Admin'::text]))) OR ((public.cabio_app_role_name() = 'SBU Manager'::text) AND (public.cabio_app_user_role_name(user_id) = ANY (ARRAY['General Manager'::text, 'Admin'::text]))))) AND (((public.cabio_app_role_name() = 'SBU Manager'::text) AND (public.cabio_app_sbu_id() = ( SELECT up.sbu_id
   FROM public.user_profile up
  WHERE (up.id = activity.user_id)))) OR ((public.cabio_app_role_name() = 'Area Manager'::text) AND (public.cabio_app_is_above(user_id) OR ((public.cabio_app_sbu_id() = ( SELECT up.sbu_id
   FROM public.user_profile up
  WHERE (up.id = activity.user_id))) AND (account_id IN ( SELECT a.id
   FROM public.account a
  WHERE (a.zone_id IN ( SELECT zc.descendant_zone_id
           FROM public.zone_closure zc
          WHERE (zc.ancestor_zone_id IN ( SELECT uz.zone_id
                   FROM public.user_zone uz
                  WHERE (uz.user_id = public.cabio_app_uid()))))))))))))))));


--
-- Name: audit_log; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.audit_log ENABLE ROW LEVEL SECURITY;

--
-- Name: audit_log audit_log_admin_gm_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY audit_log_admin_gm_read ON public.audit_log FOR SELECT USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: brand; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.brand ENABLE ROW LEVEL SECURITY;

--
-- Name: brand_annual_target; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.brand_annual_target ENABLE ROW LEVEL SECURITY;

--
-- Name: brand_annual_target brand_annual_target_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY brand_annual_target_insert ON public.brand_annual_target FOR INSERT WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: brand_annual_target brand_annual_target_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY brand_annual_target_read ON public.brand_annual_target FOR SELECT USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: brand_annual_target brand_annual_target_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY brand_annual_target_update ON public.brand_annual_target FOR UPDATE USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))) WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: brand brand_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY brand_insert ON public.brand FOR INSERT WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: brand brand_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY brand_read ON public.brand FOR SELECT USING (true);


--
-- Name: brand brand_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY brand_update ON public.brand FOR UPDATE USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))) WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: brand_vendor_target; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.brand_vendor_target ENABLE ROW LEVEL SECURITY;

--
-- Name: brand_vendor_target brand_vendor_target_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY brand_vendor_target_insert ON public.brand_vendor_target FOR INSERT WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: brand_vendor_target brand_vendor_target_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY brand_vendor_target_read ON public.brand_vendor_target FOR SELECT USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: brand_vendor_target brand_vendor_target_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY brand_vendor_target_update ON public.brand_vendor_target FOR UPDATE USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))) WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: category; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.category ENABLE ROW LEVEL SECURITY;

--
-- Name: category category_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY category_insert ON public.category FOR INSERT WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: category category_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY category_read ON public.category FOR SELECT USING (true);


--
-- Name: category category_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY category_update ON public.category FOR UPDATE USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))) WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: document; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.document ENABLE ROW LEVEL SECURITY;

--
-- Name: document document_delete; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY document_delete ON public.document FOR DELETE USING ((((product_id IS NOT NULL) AND (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))) OR ((opportunity_id IS NOT NULL) AND ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR (opportunity_id IN ( SELECT opportunity.id
   FROM public.opportunity
  WHERE (opportunity.owner_id = public.cabio_app_uid())))))));


--
-- Name: document document_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY document_insert ON public.document FOR INSERT WITH CHECK (((opportunity_id IS NULL) OR (opportunity_id IN ( SELECT opportunity.id
   FROM public.opportunity))));


--
-- Name: document document_select; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY document_select ON public.document FOR SELECT USING (((opportunity_id IS NULL) OR (opportunity_id IN ( SELECT opportunity.id
   FROM public.opportunity))));


--
-- Name: help_faq; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.help_faq ENABLE ROW LEVEL SECURITY;

--
-- Name: help_faq help_faq_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY help_faq_insert ON public.help_faq FOR INSERT WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: help_faq help_faq_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY help_faq_read ON public.help_faq FOR SELECT USING (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR ((NOT is_hidden) AND (((audience)::text = 'EVERYONE'::text) OR (((audience)::text = 'MANAGERS'::text) AND (public.cabio_app_role_name() = ANY (ARRAY['Area Manager'::text, 'SBU Manager'::text])))) AND ((public.cabio_app_role_name() IS DISTINCT FROM 'Marketing User'::text) OR (screens ?| ARRAY['marketingLeads'::text, 'trainingVideos'::text])))));


--
-- Name: help_faq help_faq_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY help_faq_update ON public.help_faq FOR UPDATE USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))) WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: help_page; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.help_page ENABLE ROW LEVEL SECURITY;

--
-- Name: help_page help_page_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY help_page_insert ON public.help_page FOR INSERT WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: help_page help_page_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY help_page_read ON public.help_page FOR SELECT USING (true);


--
-- Name: help_page help_page_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY help_page_update ON public.help_page FOR UPDATE USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))) WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: marketing_lead; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.marketing_lead ENABLE ROW LEVEL SECURITY;

--
-- Name: marketing_lead_comment; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.marketing_lead_comment ENABLE ROW LEVEL SECURITY;

--
-- Name: marketing_lead_comment marketing_lead_comment_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY marketing_lead_comment_insert ON public.marketing_lead_comment FOR INSERT WITH CHECK (((marketing_lead_id IN ( SELECT marketing_lead.id
   FROM public.marketing_lead)) AND (created_by = public.cabio_app_uid())));


--
-- Name: marketing_lead_comment marketing_lead_comment_select; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY marketing_lead_comment_select ON public.marketing_lead_comment FOR SELECT USING ((marketing_lead_id IN ( SELECT marketing_lead.id
   FROM public.marketing_lead)));


--
-- Name: marketing_lead marketing_lead_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY marketing_lead_insert ON public.marketing_lead FOR INSERT WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Marketing User'::text, 'Admin'::text, 'General Manager'::text])));


--
-- Name: marketing_lead marketing_lead_select; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY marketing_lead_select ON public.marketing_lead FOR SELECT USING (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR ((public.cabio_app_role_name() = 'SBU Manager'::text) AND (sbu_id = public.cabio_app_sbu_id())) OR ((public.cabio_app_role_name() = 'Area Manager'::text) AND (sbu_id = public.cabio_app_sbu_id()) AND (assigned_to_user_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid())))) OR (assigned_to_user_id = public.cabio_app_uid()) OR (created_by = public.cabio_app_uid())));


--
-- Name: marketing_lead marketing_lead_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY marketing_lead_update ON public.marketing_lead FOR UPDATE USING (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR (assigned_to_user_id = public.cabio_app_uid()) OR ((public.cabio_app_role_name() = 'SBU Manager'::text) AND (sbu_id = public.cabio_app_sbu_id())) OR ((public.cabio_app_role_name() = 'Area Manager'::text) AND (sbu_id = public.cabio_app_sbu_id()) AND (assigned_to_user_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid())))))) WITH CHECK (true);


--
-- Name: model; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.model ENABLE ROW LEVEL SECURITY;

--
-- Name: model model_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY model_insert ON public.model FOR INSERT WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: model model_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY model_read ON public.model FOR SELECT USING (true);


--
-- Name: model model_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY model_update ON public.model FOR UPDATE USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))) WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: notification; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.notification ENABLE ROW LEVEL SECURITY;

--
-- Name: notification notification_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY notification_insert ON public.notification FOR INSERT WITH CHECK (((created_by = public.cabio_app_uid()) OR (recipient_user_id = public.cabio_app_uid())));


--
-- Name: notification notification_select; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY notification_select ON public.notification FOR SELECT USING (((recipient_user_id = public.cabio_app_uid()) OR (created_by = public.cabio_app_uid())));


--
-- Name: notification notification_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY notification_update ON public.notification FOR UPDATE USING ((recipient_user_id = public.cabio_app_uid())) WITH CHECK ((recipient_user_id = public.cabio_app_uid()));


--
-- Name: opportunity; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.opportunity ENABLE ROW LEVEL SECURITY;

--
-- Name: opportunity_item; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.opportunity_item ENABLE ROW LEVEL SECURITY;

--
-- Name: opportunity_item opportunity_item_via_opportunity; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY opportunity_item_via_opportunity ON public.opportunity_item USING ((opportunity_id IN ( SELECT opportunity.id
   FROM public.opportunity)));


--
-- Name: opportunity_stakeholder; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.opportunity_stakeholder ENABLE ROW LEVEL SECURITY;

--
-- Name: opportunity_stakeholder opportunity_stakeholder_via_opportunity; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY opportunity_stakeholder_via_opportunity ON public.opportunity_stakeholder USING ((opportunity_id IN ( SELECT opportunity.id
   FROM public.opportunity)));


--
-- Name: opportunity opportunity_tier_visibility; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY opportunity_tier_visibility ON public.opportunity USING (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR ((public.cabio_app_role_name() = 'SBU Manager'::text) AND (sbu_id = public.cabio_app_sbu_id())) OR ((public.cabio_app_role_name() = 'Area Manager'::text) AND (sbu_id = public.cabio_app_sbu_id()) AND ((account_id IN ( SELECT account.id
   FROM public.account
  WHERE (account.zone_id IN ( SELECT zone_closure.descendant_zone_id
           FROM public.zone_closure
          WHERE (zone_closure.ancestor_zone_id IN ( SELECT user_zone.zone_id
                   FROM public.user_zone
                  WHERE (user_zone.user_id = public.cabio_app_uid()))))))) OR (owner_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid()))))) OR (owner_id = public.cabio_app_uid()) OR public.cabio_app_has_split(id) OR public.cabio_app_assigned_reminder(id)));


--
-- Name: person_quarter_target; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.person_quarter_target ENABLE ROW LEVEL SECURITY;

--
-- Name: person_quarter_target_brand; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.person_quarter_target_brand ENABLE ROW LEVEL SECURITY;

--
-- Name: person_quarter_target_brand person_quarter_target_brand_delete; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY person_quarter_target_brand_delete ON public.person_quarter_target_brand FOR DELETE USING ((EXISTS ( SELECT 1
   FROM public.person_quarter_target p
  WHERE ((p.id = person_quarter_target_brand.target_id) AND ((p.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])))))));


--
-- Name: person_quarter_target_brand person_quarter_target_brand_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY person_quarter_target_brand_insert ON public.person_quarter_target_brand FOR INSERT WITH CHECK ((EXISTS ( SELECT 1
   FROM public.person_quarter_target p
  WHERE ((p.id = person_quarter_target_brand.target_id) AND ((p.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])))))));


--
-- Name: person_quarter_target_brand person_quarter_target_brand_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY person_quarter_target_brand_read ON public.person_quarter_target_brand FOR SELECT USING ((EXISTS ( SELECT 1
   FROM public.person_quarter_target p
  WHERE (p.id = person_quarter_target_brand.target_id))));


--
-- Name: person_quarter_target_brand person_quarter_target_brand_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY person_quarter_target_brand_update ON public.person_quarter_target_brand FOR UPDATE USING ((EXISTS ( SELECT 1
   FROM public.person_quarter_target p
  WHERE ((p.id = person_quarter_target_brand.target_id) AND ((p.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))))))) WITH CHECK ((EXISTS ( SELECT 1
   FROM public.person_quarter_target p
  WHERE ((p.id = person_quarter_target_brand.target_id) AND ((p.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])))))));


--
-- Name: person_quarter_target person_quarter_target_delete; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY person_quarter_target_delete ON public.person_quarter_target FOR DELETE USING (((user_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))));


--
-- Name: person_quarter_target person_quarter_target_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY person_quarter_target_insert ON public.person_quarter_target FOR INSERT WITH CHECK (((user_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))));


--
-- Name: person_quarter_target person_quarter_target_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY person_quarter_target_read ON public.person_quarter_target FOR SELECT USING (((user_id = public.cabio_app_uid()) OR public.cabio_app_is_above(user_id) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))));


--
-- Name: person_quarter_target person_quarter_target_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY person_quarter_target_update ON public.person_quarter_target FOR UPDATE USING (((user_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])))) WITH CHECK (((user_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))));


--
-- Name: product; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.product ENABLE ROW LEVEL SECURITY;

--
-- Name: product product_delete_sbu_scoped; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY product_delete_sbu_scoped ON public.product FOR DELETE USING (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR (sbu_id = public.cabio_app_sbu_id())));


--
-- Name: product product_insert_sbu_scoped; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY product_insert_sbu_scoped ON public.product FOR INSERT WITH CHECK (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR (sbu_id = public.cabio_app_sbu_id())));


--
-- Name: product product_read_all; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY product_read_all ON public.product FOR SELECT USING (true);


--
-- Name: product product_update_sbu_scoped; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY product_update_sbu_scoped ON public.product FOR UPDATE USING (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR (sbu_id = public.cabio_app_sbu_id()))) WITH CHECK (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR (sbu_id = public.cabio_app_sbu_id())));


--
-- Name: reminder; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.reminder ENABLE ROW LEVEL SECURITY;

--
-- Name: reminder reminder_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY reminder_insert ON public.reminder FOR INSERT WITH CHECK ((activity_id IN ( SELECT activity.id
   FROM public.activity)));


--
-- Name: reminder reminder_select; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY reminder_select ON public.reminder FOR SELECT USING ((activity_id IN ( SELECT activity.id
   FROM public.activity)));


--
-- Name: reminder reminder_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY reminder_update ON public.reminder FOR UPDATE USING ((activity_id IN ( SELECT activity.id
   FROM public.activity))) WITH CHECK ((activity_id IN ( SELECT activity.id
   FROM public.activity)));


--
-- Name: sbu_seasonal_pattern; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.sbu_seasonal_pattern ENABLE ROW LEVEL SECURITY;

--
-- Name: sbu_seasonal_pattern sbu_seasonal_pattern_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY sbu_seasonal_pattern_insert ON public.sbu_seasonal_pattern FOR INSERT WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: sbu_seasonal_pattern sbu_seasonal_pattern_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY sbu_seasonal_pattern_read ON public.sbu_seasonal_pattern FOR SELECT USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: sbu_seasonal_pattern sbu_seasonal_pattern_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY sbu_seasonal_pattern_update ON public.sbu_seasonal_pattern FOR UPDATE USING ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))) WITH CHECK ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])));


--
-- Name: split; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.split ENABLE ROW LEVEL SECURITY;

--
-- Name: split split_via_opportunity; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY split_via_opportunity ON public.split USING ((opportunity_id IN ( SELECT opportunity.id
   FROM public.opportunity)));


--
-- Name: target_plan; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.target_plan ENABLE ROW LEVEL SECURITY;

--
-- Name: target_plan_account; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.target_plan_account ENABLE ROW LEVEL SECURITY;

--
-- Name: target_plan_account target_plan_account_delete; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_account_delete ON public.target_plan_account FOR DELETE USING ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE ((target_plan.user_id = public.cabio_app_uid()) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))))));


--
-- Name: target_plan_account target_plan_account_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_account_read ON public.target_plan_account FOR SELECT USING ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR ((public.cabio_app_role_name() = 'SBU Manager'::text) AND (target_plan.sbu_id = public.cabio_app_sbu_id())) OR ((target_plan.sbu_id = public.cabio_app_sbu_id()) AND ((target_plan.user_id IN ( SELECT up.id
           FROM (public.user_profile up
             JOIN public.user_zone uz ON ((uz.user_id = up.id)))
          WHERE (uz.zone_id IN ( SELECT zone_closure.descendant_zone_id
                   FROM public.zone_closure
                  WHERE (zone_closure.ancestor_zone_id IN ( SELECT user_zone.zone_id
                           FROM public.user_zone
                          WHERE (user_zone.user_id = public.cabio_app_uid()))))))) OR (target_plan.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))))) OR (target_plan.user_id = public.cabio_app_uid())))));


--
-- Name: target_plan_account target_plan_account_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_account_update ON public.target_plan_account FOR UPDATE USING ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE ((target_plan.user_id = public.cabio_app_uid()) OR (target_plan.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) AND (target_plan.user_id <> public.cabio_app_uid())))))) WITH CHECK ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE ((target_plan.user_id = public.cabio_app_uid()) OR (target_plan.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) AND (target_plan.user_id <> public.cabio_app_uid()))))));


--
-- Name: target_plan_account target_plan_account_write; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_account_write ON public.target_plan_account FOR INSERT WITH CHECK ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE (target_plan.user_id = public.cabio_app_uid()))));


--
-- Name: target_plan_brand_split; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.target_plan_brand_split ENABLE ROW LEVEL SECURITY;

--
-- Name: target_plan_brand_split target_plan_brand_split_delete; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_brand_split_delete ON public.target_plan_brand_split FOR DELETE USING ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE ((target_plan.user_id = public.cabio_app_uid()) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))))));


--
-- Name: target_plan_brand_split target_plan_brand_split_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_brand_split_read ON public.target_plan_brand_split FOR SELECT USING ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR ((public.cabio_app_role_name() = 'SBU Manager'::text) AND (target_plan.sbu_id = public.cabio_app_sbu_id())) OR ((target_plan.sbu_id = public.cabio_app_sbu_id()) AND ((target_plan.user_id IN ( SELECT up.id
           FROM (public.user_profile up
             JOIN public.user_zone uz ON ((uz.user_id = up.id)))
          WHERE (uz.zone_id IN ( SELECT zone_closure.descendant_zone_id
                   FROM public.zone_closure
                  WHERE (zone_closure.ancestor_zone_id IN ( SELECT user_zone.zone_id
                           FROM public.user_zone
                          WHERE (user_zone.user_id = public.cabio_app_uid()))))))) OR (target_plan.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))))) OR (target_plan.user_id = public.cabio_app_uid())))));


--
-- Name: target_plan_brand_split target_plan_brand_split_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_brand_split_update ON public.target_plan_brand_split FOR UPDATE USING ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE ((target_plan.user_id = public.cabio_app_uid()) OR (target_plan.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) AND (target_plan.user_id <> public.cabio_app_uid())))))) WITH CHECK ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE ((target_plan.user_id = public.cabio_app_uid()) OR (target_plan.user_id IN ( SELECT user_profile.id
           FROM public.user_profile
          WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) AND (target_plan.user_id <> public.cabio_app_uid()))))));


--
-- Name: target_plan_brand_split target_plan_brand_split_write; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_brand_split_write ON public.target_plan_brand_split FOR INSERT WITH CHECK ((target_plan_id IN ( SELECT target_plan.id
   FROM public.target_plan
  WHERE (target_plan.user_id = public.cabio_app_uid()))));


--
-- Name: target_plan target_plan_delete; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_delete ON public.target_plan FOR DELETE USING (((user_id = public.cabio_app_uid()) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))));


--
-- Name: target_plan target_plan_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_read ON public.target_plan FOR SELECT USING (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) OR ((public.cabio_app_role_name() = 'SBU Manager'::text) AND (sbu_id = public.cabio_app_sbu_id())) OR ((sbu_id = public.cabio_app_sbu_id()) AND ((user_id IN ( SELECT up.id
   FROM (public.user_profile up
     JOIN public.user_zone uz ON ((uz.user_id = up.id)))
  WHERE (uz.zone_id IN ( SELECT zone_closure.descendant_zone_id
           FROM public.zone_closure
          WHERE (zone_closure.ancestor_zone_id IN ( SELECT user_zone.zone_id
                   FROM public.user_zone
                  WHERE (user_zone.user_id = public.cabio_app_uid()))))))) OR (user_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid()))))) OR (user_id = public.cabio_app_uid())));


--
-- Name: target_plan target_plan_update; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_update ON public.target_plan FOR UPDATE USING (((user_id = public.cabio_app_uid()) OR (user_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) AND (user_id <> public.cabio_app_uid())))) WITH CHECK (((user_id = public.cabio_app_uid()) OR (user_id IN ( SELECT user_profile.id
   FROM public.user_profile
  WHERE (user_profile.manager_id = public.cabio_app_uid()))) OR ((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) AND (user_id <> public.cabio_app_uid()))));


--
-- Name: target_plan target_plan_write; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY target_plan_write ON public.target_plan FOR INSERT WITH CHECK ((user_id = public.cabio_app_uid()));


--
-- Name: work_handover; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.work_handover ENABLE ROW LEVEL SECURITY;

--
-- Name: work_handover work_handover_insert; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY work_handover_insert ON public.work_handover FOR INSERT WITH CHECK (((public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text])) AND (done_by = public.cabio_app_uid())));


--
-- Name: work_handover work_handover_select; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY work_handover_select ON public.work_handover FOR SELECT USING (((to_user_id = public.cabio_app_uid()) OR (from_user_id = public.cabio_app_uid()) OR (public.cabio_app_role_name() = ANY (ARRAY['Admin'::text, 'General Manager'::text]))));


--
-- PostgreSQL database dump complete
--

\unrestrict abw0GgpE9dttSdz1x9frmT6KEJHgQ69JteLivn2V9wRgjBwPDCKi77NWuCvarCR

