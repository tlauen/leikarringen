// Reint filformat: berre offentlege arrangementsfelt, ingen Spond-innlogging.
(function (root) {
  const encoder = new TextEncoder();
  const oslo = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'Europe/Oslo', year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23',
  });
  function text(value) {
    return String(value || '').replace(/\\/g, '\\\\').replace(/\r\n|\r|\n/g, '\\n')
      .replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/g, '');
  }
  function fold(line) {
    let result = '', chunk = '', size = 0;
    for (const char of line) {
      const bytes = encoder.encode(char).length;
      if (size + bytes > 75) { result += chunk + '\r\n'; chunk = ' '; size = 1; }
      chunk += char; size += bytes;
    }
    return result + chunk;
  }
  function date(value) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) throw new Error('Ugyldig dato.');
    const parsed = new Date(value + 'T12:00:00Z');
    if (Number.isNaN(+parsed) || parsed.toISOString().slice(0, 10) !== value) throw new Error('Ugyldig dato.');
    return value.replaceAll('-', '');
  }
  function timestamp(value) { return value.toISOString().replace(/[-:]/g, '').replace(/\.\d{3}Z$/, 'Z'); }
  function utc(day, time) {
    date(day);
    if (!/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(time)) throw new Error('Ugyldig klokkeslett.');
    const target = Date.parse(`${day}T${time}:00Z`);
    let instant = target;
    // Finn UTC-øyeblikket som gir den ønska lokale datoen og tida i Oslo.
    for (let i = 0; i < 4; i++) {
      const parts = Object.fromEntries(oslo.formatToParts(new Date(instant)).map(p => [p.type, p.value]));
      const local = Date.parse(`${parts.year}-${parts.month}-${parts.day}T${parts.hour}:${parts.minute}:${parts.second}Z`);
      if (local === target) return new Date(instant);
      instant += target - local;
    }
    throw new Error('Klokkeslettet finst ikkje i norsk tid ved overgangen til sommartid.');
  }
  function calendar(events, now = new Date()) {
    if (!events.length) throw new Error('Vel minst éi øving.');
    const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Leikarringen i BUL Oslo//Semesterplan//NN', 'CALSCALE:GREGORIAN'];
    for (const event of events) {
      const start = date(event.dato);
      date(event.sluttdato);
      if (event.sluttdato < event.dato) throw new Error('Sluttdato er før startdato.');
      if (!/^[a-z0-9-]+$/.test(event.id)) throw new Error('Arrangementet manglar ein gyldig ID.');
      lines.push('BEGIN:VEVENT', `UID:${event.id}@leikarringen.bul.no`, `DTSTAMP:${timestamp(now)}`);
      if (event.fra || event.til) {
        if (!event.fra || !event.til) throw new Error('Fyll inn både start- og sluttid.');
        const from = utc(event.dato, event.fra), to = utc(event.sluttdato, event.til);
        if (to <= from) throw new Error('Sluttid må vere etter starttid.');
        lines.push(`DTSTART:${timestamp(from)}`, `DTEND:${timestamp(to)}`);
      } else {
        const exclusiveEnd = new Date(event.sluttdato + 'T12:00:00Z');
        exclusiveEnd.setUTCDate(exclusiveEnd.getUTCDate() + 1);
        lines.push(`DTSTART;VALUE=DATE:${start}`, `DTEND;VALUE=DATE:${date(exclusiveEnd.toISOString().slice(0, 10))}`);
      }
      const description = [event.instruktor ? `Instruktør: ${event.instruktor}` : '', event.musikar ? `Musikar: ${event.musikar}` : '', event.omtale || '', !event.fra ? 'Klokkeslett er ikkje fastsett. Kontroller tid i Spond før du lagrar.' : ''].filter(Boolean).join('\n\n');
      lines.push(`SUMMARY:${text(event.gruppenamn + (event.tema ? ' – ' + event.tema : ''))}`, `LOCATION:${text(event.stad)}`, `DESCRIPTION:${text(description)}`, 'END:VEVENT');
    }
    lines.push('END:VCALENDAR');
    return lines.map(fold).join('\r\n') + '\r\n';
  }
  root.SpondExport = {calendar};
  if (typeof module !== 'undefined' && module.exports) module.exports = {calendar};
})(globalThis);
