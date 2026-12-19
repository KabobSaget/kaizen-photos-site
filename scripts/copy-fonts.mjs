// Copies the self-hosted Oswald font files (SIL Open Font License) into public/.
// Run with `npm run fonts` after Dependabot updates @fontsource/oswald.
import { copyFileSync, mkdirSync } from "node:fs";

const src = "node_modules/@fontsource/oswald";
const dest = "public/assets/fonts";
mkdirSync(dest, { recursive: true });
for (const weight of ["400", "600"]) {
  copyFileSync(`${src}/files/oswald-latin-${weight}-normal.woff2`, `${dest}/oswald-${weight}.woff2`);
}
copyFileSync(`${src}/LICENSE`, `${dest}/OFL-LICENSE.txt`);
console.log("Fonts copied to", dest);
