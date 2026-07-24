-- Run this once in Supabase -> SQL Editor -> New Query -> Run.
-- Creates every table the backend needs.

create table if not exists businesses (
    id serial primary key,
    name text not null,
    niche text,
    location text,
    address text,
    phone text,
    website text,
    email text,
    has_website boolean default false,
    is_email_sent boolean default false,
    created_at timestamp default now()
);
create index if not exists idx_businesses_niche on businesses(niche);
create index if not exists idx_businesses_location on businesses(location);
create index if not exists idx_businesses_email on businesses(email);
create index if not exists idx_businesses_sent on businesses(is_email_sent);

create table if not exists website_audits (
    id serial primary key,
    business_id integer unique references businesses(id) on delete cascade,
    load_time_seconds float,
    is_mobile_responsive boolean,
    has_booking_feature boolean,
    broken_links_count integer default 0,
    loopholes jsonb default '[]',
    audited_at timestamp default now()
);

create table if not exists email_drafts (
    id serial primary key,
    business_id integer references businesses(id) on delete cascade,
    subject text,
    body text,
    qa_score integer,
    qa_feedback text,
    rewrite_count integer default 0,
    approved boolean default false,
    sent boolean default false,
    created_at timestamp default now()
);

create table if not exists responses (
    id serial primary key,
    business_id integer references businesses(id) on delete cascade,
    status text default 'Pending',
    notes text,
    updated_at timestamp default now()
);

create table if not exists weekly_reports (
    id serial primary key,
    week_start timestamp,
    week_end timestamp,
    total_emails_sent integer default 0,
    niche_breakdown jsonb default '{}',
    response_breakdown jsonb default '{}',
    ai_insight_summary text,
    created_at timestamp default now()
);
