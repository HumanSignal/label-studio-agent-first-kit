// Contract extraction: the contract PDF on the left, a form of key terms on the right.
// Each project supplies its own label lists through params (see params.json); nothing
// here hard-codes them beyond the defaults below.

const DEFAULT_GOVERNING_LAW = ["England and Wales", "New York", "Delaware", "California", "Other"];
const DEFAULT_YES_NO = ["Yes", "No", "Not stated"];

// One entry per form field. `param` names the paramsSchema list that holds its labels.
const FIELDS = [
  { key: "governingLaw", title: "Governing law", kind: "choice", param: "governingLaw", hint: "Which jurisdiction's law governs the agreement?" },
  { key: "terminationForConvenience", title: "Termination for convenience", kind: "choice", param: "terminationForConvenience", hint: "Can a party end the agreement without cause?" },
  { key: "capOnLiability", title: "Cap on liability", kind: "choice", param: "capOnLiability", hint: "Is either party's total liability capped?" },
  { key: "nonCompete", title: "Non-compete", kind: "choice", param: "nonCompete", hint: "Is a party restricted from working with competitors?" },
  { key: "auditRights", title: "Audit rights", kind: "choice", param: "auditRights", hint: "Can a party audit the other's books or compliance?" },
  { key: "expirationDate", title: "Expiration date", kind: "date", hint: "YYYY-MM-DD" },
  { key: "renewalTerm", title: "Renewal term", kind: "text", hint: "How and for how long the agreement renews" },
];

const STYLE = `
.ce { display: flex; height: 100%; min-height: 640px; font-family: Inter, system-ui, -apple-system, sans-serif; color: #1f2328; background: #f6f7f9; }
.ce-doc { flex: 1 1 auto; min-width: 0; display: flex; flex-direction: column; border-right: 1px solid #e3e6ea; background: #eef0f3; }
.ce-tb { display: flex; align-items: center; gap: 8px; padding: 6px 10px; background: #fff; border-bottom: 1px solid #e3e6ea; }
.ce-tb-title { font-size: 13px; font-weight: 600; margin-right: auto; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ce-vp { flex: 1 1 auto; min-height: 0; position: relative; }
.ce-form { flex: 0 0 380px; display: flex; flex-direction: column; background: #fff; overflow: auto; }
.ce-form-h { padding: 16px 20px 8px; }
.ce-form-h h2 { margin: 0; font-size: 15px; font-weight: 600; }
.ce-form-h p { margin: 4px 0 0; font-size: 12px; color: #6a737d; }
.ce-progress { height: 4px; border-radius: 2px; background: #eef0f3; margin: 10px 0 0; overflow: hidden; }
.ce-progress > span { display: block; height: 100%; background: #ff7557; transition: width .2s ease-out; }
.ce-field { padding: 14px 20px; border-top: 1px solid #f0f1f3; }
.ce-field label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 2px; }
.ce-field .hint { font-size: 12px; color: #6a737d; margin-bottom: 8px; }
.ce-pills { display: flex; flex-wrap: wrap; gap: 6px; }
.ce-pill { border: 1px solid #d0d5dc; background: #fff; border-radius: 999px; padding: 5px 12px; font-size: 13px; cursor: pointer; color: #1f2328; }
.ce-pill:hover { border-color: #ff7557; }
.ce-pill[aria-pressed="true"] { background: #fff1ed; border-color: #ff7557; color: #c2401f; font-weight: 600; }
.ce-pill:disabled { cursor: default; opacity: .7; }
.ce-input, .ce-select, .ce-text { width: 100%; box-sizing: border-box; border: 1px solid #d0d5dc; border-radius: 8px; padding: 7px 10px; font: inherit; font-size: 13px; background: #fff; color: #1f2328; }
.ce-text { min-height: 64px; resize: vertical; }
.ce-input:focus, .ce-select:focus, .ce-text:focus { outline: 2px solid #ffd2c6; border-color: #ff7557; }
.ce-clear { margin-left: 6px; font-size: 12px; color: #6a737d; background: none; border: 0; cursor: pointer; text-decoration: underline; }
.ce-empty { padding: 24px; font-size: 13px; color: #6a737d; }
`;

const regionIdFor = (key) => `field-${key}`;

// "/storage-data/uploaded/?filepath=upload/1/7c232d73-01_acme.pdf" -> "01_acme.pdf"
function fileNameFrom(url) {
  if (!url) return "";
  const last = decodeURIComponent(String(url)).split(/[/=]/).pop() || "";
  return last.replace(/^[0-9a-f]{8}-/, "");
}

function readValue(region) {
  if (!region) return "";
  return region._value == null ? "" : region._value;
}

function labelsFor(field, params) {
  if (field.kind !== "choice") return [];
  const list = params && Array.isArray(params[field.param]) ? params[field.param] : null;
  if (list && list.length) return list.map(String);
  return field.param === "governingLaw" ? DEFAULT_GOVERNING_LAW : DEFAULT_YES_NO;
}

const ChoiceField = ({ field, labels, value, onChange, readOnly }) => {
  if (labels.length > 6) {
    return (
      <select className="ce-select" value={value} disabled={readOnly} onChange={(e) => onChange(e.target.value)}>
        <option value="">Select…</option>
        {labels.map((l) => (
          <option key={l} value={l}>{l}</option>
        ))}
      </select>
    );
  }
  return (
    <div className="ce-pills" role="radiogroup" aria-label={field.title}>
      {labels.map((l) => (
        <button
          key={l}
          type="button"
          className="ce-pill"
          aria-pressed={value === l}
          disabled={readOnly}
          onClick={() => onChange(value === l ? "" : l)}
        >
          {l}
        </button>
      ))}
    </div>
  );
};

const PdfPane = ({ url, title }) => {
  const IC = typeof window !== "undefined" ? window.InterfaceComponents : null;
  const DocumentCanvas = IC && IC.DocumentCanvas;
  if (!url) return <div className="ce-empty">This task has no PDF.</div>;
  if (!DocumentCanvas) {
    return (
      <div className="ce-empty">
        Document viewer unavailable here. <a href={url} target="_blank" rel="noreferrer">Open the PDF</a>
      </div>
    );
  }
  return (
    <DocumentCanvas documentUrl={String(url)} tools={["select"]} pageMode="continuous" regions={[]} readOnly fromName="doc" toName="pdf">
      <div style={{ display: "flex", flexDirection: "column", height: "100%" }}>
        <DocumentCanvas.Toolbar className="ce-tb">
          <span className="ce-tb-title">{title}</span>
          <DocumentCanvas.PageNavigator />
          <DocumentCanvas.ZoomControls />
        </DocumentCanvas.Toolbar>
        <div className="ce-vp">
          <DocumentCanvas.Viewport />
        </div>
      </div>
    </DocumentCanvas>
  );
};

const ContractExtraction = (props) => {
  const { task, regions, params, readOnly, addRegion, updateRegion, deleteRegion } = props;
  const data = (task && task.data) || {};
  const url = getField(data, (params && params.pdfField) || "pdf");
  const title = getField(data, (params && params.titleField) || "title") || fileNameFrom(url) || "Contract";

  const byKey = useMemo(() => {
    const m = {};
    (regions || []).forEach((r) => {
      if (r && r._field) m[r._field] = r;
    });
    return m;
  }, [regions]);

  const setValue = useCallback(
    (field, value) => {
      const id = regionIdFor(field.key);
      const existing = byKey[field.key];
      const v = typeof value === "string" ? value : "";
      if (!v.trim()) {
        if (existing) deleteRegion(existing.id);
        return;
      }
      const patch = {
        _value: v,
        labels: field.kind === "choice" ? [v] : [],
        text: `${field.title}: ${v}`,
      };
      if (existing) updateRegion(existing.id, patch);
      else
        addRegion({
          id,
          type: field.kind === "choice" ? "choices" : "textarea",
          _field: field.key,
          score: null,
          hidden: false,
          locked: false,
          selected: false,
          parentId: null,
          ...patch,
        });
    },
    [byKey, addRegion, updateRegion, deleteRegion]
  );

  const filled = FIELDS.filter((f) => readValue(byKey[f.key])).length;

  return (
    <div className="ce">
      <style>{STYLE}</style>
      <div className="ce-doc">
        <PdfPane url={url} title={String(title)} />
      </div>
      <div className="ce-form">
        <div className="ce-form-h">
          <h2>Key terms</h2>
          <p>{filled} of {FIELDS.length} fields filled</p>
          <div className="ce-progress"><span style={{ width: `${(filled / FIELDS.length) * 100}%` }} /></div>
        </div>
        {FIELDS.map((field) => {
          const value = readValue(byKey[field.key]);
          return (
            <div className="ce-field" key={field.key}>
              <label htmlFor={`ce-${field.key}`}>{field.title}</label>
              <div className="hint">{field.hint}</div>
              {field.kind === "choice" ? (
                <ChoiceField field={field} labels={labelsFor(field, params)} value={value} readOnly={readOnly} onChange={(v) => setValue(field, v)} />
              ) : field.kind === "date" ? (
                <input id={`ce-${field.key}`} className="ce-input" type="date" value={value} disabled={readOnly} onChange={(e) => setValue(field, e.target.value)} />
              ) : (
                <textarea id={`ce-${field.key}`} className="ce-text" value={value} disabled={readOnly} onChange={(e) => setValue(field, e.target.value)} />
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ── Schemas ──────────────────────────────────────────────────────────────────

const inputSchema = {
  type: "object",
  properties: {
    pdfField: { type: "dataField", dataType: "string", default: "pdf", description: "URL of the contract PDF" },
    titleField: { type: "dataField", dataType: "string", default: "title", optional: true, description: "Contract title shown above the document" },
  },
};

const labelList = (title, defaults, description) => ({
  type: "array",
  items: { type: "string" },
  title,
  default: defaults,
  description,
});

const paramsSchema = {
  type: "object",
  properties: {
    governingLaw: labelList("Governing law labels", DEFAULT_GOVERNING_LAW, "Jurisdictions annotators can pick"),
    terminationForConvenience: labelList("Termination for convenience labels", DEFAULT_YES_NO),
    capOnLiability: labelList("Cap on liability labels", DEFAULT_YES_NO),
    nonCompete: labelList("Non-compete labels", DEFAULT_YES_NO),
    auditRights: labelList("Audit rights labels", DEFAULT_YES_NO),
    pdfField: { type: "dataField", default: "pdf", title: "PDF field" },
    titleField: { type: "dataField", default: "title", title: "Title field" },
  },
  required: ["governingLaw", "terminationForConvenience", "capOnLiability", "nonCompete", "auditRights"],
};

const outputSchema = {
  type: "object",
  properties: {
    governingLaw: { type: "string", enum: DEFAULT_GOVERNING_LAW, $param: "governingLaw", description: "Jurisdiction whose law governs the agreement" },
    terminationForConvenience: { type: "string", enum: DEFAULT_YES_NO, $param: "terminationForConvenience", description: "Whether a party may terminate without cause" },
    capOnLiability: { type: "string", enum: DEFAULT_YES_NO, $param: "capOnLiability", description: "Whether total liability is capped" },
    nonCompete: { type: "string", enum: DEFAULT_YES_NO, $param: "nonCompete", description: "Whether a party is restricted from working with competitors" },
    auditRights: { type: "string", enum: DEFAULT_YES_NO, $param: "auditRights", description: "Whether a party may audit the other's records or compliance" },
    expirationDate: { type: "string", description: "Date the agreement expires, as YYYY-MM-DD" },
    renewalTerm: { type: "string", description: "Short description of how the agreement renews" },
  },
};

// ── Serialization ────────────────────────────────────────────────────────────

function getResults(regions) {
  return (regions || [])
    .filter((r) => r && r._field && r._value)
    .map((r) => {
      const field = FIELDS.find((f) => f.key === r._field);
      if (!field) return null;
      return field.kind === "choice"
        ? { id: r.id, from_name: field.key, to_name: "data", type: "choices", value: { choices: [r._value] } }
        : { id: r.id, from_name: field.key, to_name: "data", type: "textarea", value: { text: [r._value] } };
    })
    .filter(Boolean);
}

function parseResults(results) {
  const regions = [];
  (results || []).forEach((res) => {
    const field = res && FIELDS.find((f) => f.key === res.from_name);
    if (!field || regions.some((r) => r._field === field.key)) return;
    const v = res.value || {};
    const raw = field.kind === "choice" ? (v.choices || [])[0] : (v.text || [])[0];
    if (raw == null || raw === "") return;
    const value = String(raw);
    regions.push({
      id: regionIdFor(field.key),
      type: field.kind === "choice" ? "choices" : "textarea",
      _field: field.key,
      _value: value,
      labels: field.kind === "choice" ? [value] : [],
      text: `${field.title}: ${value}`,
      score: res.score == null ? null : res.score,
      hidden: false,
      locked: false,
      selected: false,
      parentId: null,
    });
  });
  return { regions, relations: [] };
}

({
  default: ContractExtraction,
  specVersion: 1,
  inputSchema,
  paramsSchema,
  outputSchema,
  getResults,
  parseResults,
  requiredComponents: ["DocumentCanvas"],
})
