// Строка «Open source» для таблиц сравнения и карточек приложений.
//
// Булев флаг openSource размывает разницу между OSI open source и
// source-available лицензиями (FSL, BSL): у Manager (FSL-1.1-Apache-2.0) и
// Akaunting (BSL) код публичный, но лицензия не открыта по OSI, и проза
// страниц прямо называет их source-available. Булев «Yes» в таблице рядом
// с такой прозой читается как взаимоисключающее утверждение (замечание
// панели сравнений), поэтому лицензии source-available рендерятся явно.
//
// Приоритет:
//   1) sourceAvailable === true — явный маркер записи (тег из
//      sourceAvailableLicense, при отсутствии — из строки license);
//   2) строка license с меткой FSL/BSL — source-available, не OSI;
//   3) иначе булев флаг: Yes / No / — .
export interface OpenSourceLike {
  openSource?: boolean | null;
  license?: string | null;
  sourceAvailable?: boolean;
  sourceAvailableLicense?: string | null;
}

// Метка source-available лицензии из строки license: FSL с версией целиком
// (FSL-1.1-Apache-2.0, FSL-1.1-MIT), иначе BSL. Остальные лицензии (GPL, MIT,
// Elastic и т.д.) метки не получают.
const licenseTag = (license?: string | null): string | null => {
  const s = String(license ?? '');
  if (/FSL-1\.1-Apache-2\.0/i.test(s)) return 'FSL-1.1-Apache-2.0';
  const fsl = s.match(/FSL-[\w.-]+/i);
  if (fsl) return fsl[0];
  if (/BSL|Business Source/i.test(s)) return 'BSL';
  return null;
};

export const openSourceLabel = (app: OpenSourceLike): string | null => {
  const tag = app.sourceAvailableLicense || licenseTag(app.license);
  if (app.sourceAvailable === true || tag) {
    return tag ? `Source-available (${tag})` : 'Source-available';
  }
  if (app.openSource === true) return 'Yes';
  if (app.openSource === false) return 'No';
  return null;
};
