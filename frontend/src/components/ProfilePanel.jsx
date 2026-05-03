import {
  Bot,
  BriefcaseBusiness,
  CheckCircle2,
  Cloud,
  Code2,
  Database,
  ExternalLink,
  GraduationCap,
  Github,
  Link as LinkIcon,
  Linkedin,
  Mail,
  MapPin,
  Phone,
  Server,
  Sparkles,
} from "lucide-react";

const preferredStrengths = ["Backend", "Infrastructure", "AI development tools"];

function normalizeLabel(value = "") {
  return value.toLowerCase().replace(/[^a-z0-9]+/g, "");
}

function skillIcon(label) {
  const normalized = normalizeLabel(label);
  if (normalized.includes("backend")) {
    return Server;
  }
  if (normalized.includes("infrastructure") || normalized.includes("cloud")) {
    return Cloud;
  }
  if (normalized.includes("data")) {
    return Database;
  }
  if (normalized.includes("ai")) {
    return Bot;
  }
  if (normalized.includes("testing")) {
    return CheckCircle2;
  }
  return Code2;
}

function linkIcon(label) {
  const normalized = normalizeLabel(label);
  if (normalized.includes("linkedin")) {
    return Linkedin;
  }
  if (normalized.includes("github")) {
    return Github;
  }
  return LinkIcon;
}

function buildStrengths(skills = []) {
  const selected = preferredStrengths
    .map((label) => skills.find((skill) => skill.label === label))
    .filter(Boolean);

  const fallback = skills.filter(
    (skill) => !selected.some((selectedSkill) => selectedSkill.label === skill.label),
  );

  return [...selected, ...fallback].slice(0, 3);
}

function contactItems(contact = {}) {
  return [
    contact.email && {
      icon: Mail,
      value: contact.email,
    },
    contact.phone && {
      icon: Phone,
      value: contact.phone,
    },
    contact.location && {
      icon: MapPin,
      value: contact.location,
    },
  ].filter(Boolean);
}

function StrengthItem({ item }) {
  const Icon = skillIcon(item.label);

  return (
    <article className="strength-item">
      <span className="icon-chip" aria-hidden="true">
        <Icon size={18} strokeWidth={2} />
      </span>
      <div>
        <h3>{item.label}</h3>
        <p>{item.value}</p>
      </div>
    </article>
  );
}

function ExperienceItem({ item }) {
  const highlights = item.highlights?.slice(0, 2) || [];

  return (
    <article className="timeline-item">
      <div className="timeline-marker" aria-hidden="true">
        <BriefcaseBusiness size={16} strokeWidth={2.2} />
      </div>
      <div className="timeline-copy">
        <div className="timeline-heading">
          <h3>{item.company}</h3>
          <span>{item.range}</span>
        </div>
        <p className="role">{item.role}</p>
        {highlights.length > 0 && (
          <ul className="timeline-highlights">
            {highlights.map((highlight) => (
              <li key={highlight}>{highlight}</li>
            ))}
          </ul>
        )}
      </div>
    </article>
  );
}

function ProfileLink({ link }) {
  const Icon = linkIcon(link.label);

  return (
    <a href={link.href} target="_blank" rel="noreferrer">
      <Icon size={17} strokeWidth={2.2} />
      {link.label}
      <ExternalLink size={14} strokeWidth={2.2} />
    </a>
  );
}

function ContactItem({ item }) {
  const Icon = item.icon;

  return (
    <span>
      <Icon size={16} strokeWidth={2.1} />
      {item.value}
    </span>
  );
}

export default function ProfilePanel({ profile, isLoading, error }) {
  if (isLoading) {
    return (
      <section className="profile-panel" aria-label="Portfolio overview">
        <div className="profile-state">
          <Sparkles size={18} strokeWidth={2.2} />
          Loading resume profile
        </div>
      </section>
    );
  }

  if (error || !profile) {
    return (
      <section className="profile-panel" aria-label="Portfolio overview">
        <div className="profile-state is-error">
          <Sparkles size={18} strokeWidth={2.2} />
          {error || "Resume profile is unavailable."}
        </div>
      </section>
    );
  }

  const strengths = buildStrengths(profile.skills);
  const contacts = contactItems(profile.contact);

  return (
    <section className="profile-panel" aria-label="Portfolio overview">
      <header className="profile-hero">
        <div className="eyebrow-row">
          <div className="availability">
            <span aria-hidden="true" />
            {profile.headline}
          </div>
          <div className="ai-badge">
            <Sparkles size={15} strokeWidth={2.2} />
            Local resume AI
          </div>
        </div>
        <h1>{profile.name}</h1>
        {(contacts.length > 0 || profile.links?.length > 0) && (
          <div className="profile-connect" aria-label="Contact and profile links">
            {contacts.map((item) => (
              <ContactItem item={item} key={item.value} />
            ))}
            {profile.links?.map((link) => (
              <ProfileLink link={link} key={link.label} />
            ))}
          </div>
        )}
        {profile.summary && <p>{profile.summary}</p>}
      </header>

      {profile.metrics?.length > 0 && (
        <section className="section-block" aria-labelledby="metrics-heading">
          <h2 id="metrics-heading">Resume Stats</h2>
          <div className="metric-strip" aria-label="Resume metrics">
            {profile.metrics.map((metric) => (
              <div key={`${metric.value}-${metric.label}`}>
                <strong>{metric.value}</strong>
                <span>{metric.label}</span>
              </div>
            ))}
          </div>
        </section>
      )}

      {strengths.length > 0 && (
        <section className="section-block" aria-labelledby="strengths-heading">
          <h2 id="strengths-heading">Core Strengths</h2>
          <div className="strength-grid">
            {strengths.map((item) => (
              <StrengthItem item={item} key={item.label} />
            ))}
          </div>
        </section>
      )}

      {profile.experience?.length > 0 && (
        <section className="section-block" aria-labelledby="experience-heading">
          <h2 id="experience-heading">Experience</h2>
          <div className="timeline">
            {profile.experience.map((item) => (
              <ExperienceItem item={item} key={`${item.company}-${item.role}`} />
            ))}
          </div>
        </section>
      )}

      {profile.education?.length > 0 && (
        <section className="section-block" aria-labelledby="education-heading">
          <h2 id="education-heading">Education</h2>
          {profile.education.map((item) => (
            <article className="education-band" aria-label={item.school} key={item.school}>
              <span className="icon-chip" aria-hidden="true">
                <GraduationCap size={18} strokeWidth={2.1} />
              </span>
              <div>
                <h2>{item.degree}</h2>
                <p>
                  {item.school}
                  {item.completed ? ` · Completed ${item.completed}` : ""}
                </p>
              </div>
            </article>
          ))}
        </section>
      )}
    </section>
  );
}
