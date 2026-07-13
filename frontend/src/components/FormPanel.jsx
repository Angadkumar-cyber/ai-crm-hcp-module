import { useSelector } from 'react-redux';

// One text field. readOnly everywhere — the video's rule:
// the AI fills the form, the user never types here.
function Field({ label, value, hint, textarea, placeholder }) {
  return (
    <div className="field">
      <label>{label}</label>
      {textarea ? (
        <textarea value={value || ''} readOnly rows={3} placeholder={placeholder || ''} />
      ) : (
        <input value={value || ''} readOnly placeholder={placeholder || ''} />
      )}
      {hint && <div className="hint">{hint}</div>}
    </div>
  );
}

export default function FormPanel() {
  const form = useSelector((state) => state.form); // re-renders whenever the AI updates the store

  return (
    <div className="panel form-panel">
      <h2 className="form-title">Interaction Details {form.id ? `(#${form.id})` : ''}</h2>
      <p className="form-subtitle">
        This form is filled automatically by the AI Assistant on the right — do not fill it manually.
      </p>

      <div className="grid-2">
        <Field label="HCP Name" value={form.hcp_name} placeholder="No interaction logged yet" />
        <Field label="Interaction Type" value={form.interaction_type} />
      </div>

      <Field label="Interaction Date" value={form.interaction_date} />

      <Field
        label="Topics Discussed"
        value={form.topics_discussed}
        textarea
        placeholder="Key discussion points..."
        hint=""
      />

      <div className="section-title">Materials Shared / Samples Distributed</div>
      <Field label="Materials Shared" value={form.materials_shared} placeholder="No materials added." />
      <Field label="Samples Distributed" value={form.samples_distributed} placeholder="No samples added." />

      <div className="section-title">Observed/Inferred HCP Sentiment</div>
      <div className="sentiment-row">
        {['Positive', 'Neutral', 'Negative'].map((s) => (
          <label key={s} className="sentiment-option">
            <input type="radio" name="sentiment" checked={form.sentiment === s} readOnly />
            {s === 'Positive' ? '😊' : s === 'Neutral' ? '😐' : '😞'} {s}
          </label>
        ))}
      </div>

      <Field label="Outcomes" value={form.outcomes} textarea placeholder="Key outcomes or agreements..." />
      <Field label="Follow-up Actions" value={form.follow_up_actions} textarea placeholder="Next steps..." />
    </div>
  );
}