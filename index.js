/**
 * kindle-frame-controller-dsh — a DSH bundle that ships the Kindle 播放控制器 skill.
 *
 * The bundle registers one skill provider on `ctx.skills`. The provider reads
 * `skills/kindle-frame-controller/SKILL.md` from this package on every lookup, so
 * the instruction body is never duplicated in code and the assets/references that
 * the body refers to resolve from the same directory (`assets/...`, `references/...`).
 *
 * Rank 600 mirrors `BUNDLED_SKILL_RANK` from `@deepseek-ai/dsh-skill`; a copy under
 * `~/.dsh/skills` (rank 400) deliberately wins, so a locally edited copy overrides
 * the packaged one without uninstalling the bundle.
 */

import { readFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'

const PROVIDER_NAME = 'kindle-frame'
const SKILL_NAME = 'kindle-frame-controller'
const SKILL_RANK = 600
const SKILL_ROOT_URL = new URL('./skills/kindle-frame-controller/', import.meta.url)
const SKILL_FILE_URL = new URL('./skills/kindle-frame-controller/SKILL.md', import.meta.url)
const RESOURCE_BASE = { kind: 'directory', path: fileURLToPath(SKILL_ROOT_URL) }
const INVOCATION = { modelInvocable: true, userInvocable: true }
const FALLBACK_DESCRIPTION =
  'Control a jailbroken Kindle e-ink device as a rotating frame display: HTTP slideshow, SSH push, data-driven info panels, and a work-log ledger. Use when the user asks to push images to a Kindle, change slideshow interval or photo order, build a Kindle info panel, or maintain a work ledger.'

/** Parse the small YAML subset the skill frontmatter uses: `key: value` lines, optional quotes. */
function parseFrontmatter(block) {
  const meta = {}
  for (const line of block.split(/\r?\n/)) {
    const entry = /^([A-Za-z0-9_-]+):[ \t]*(.*)$/.exec(line)
    if (entry === null) continue
    const key = entry[1]
    let value = entry[2].trim()
    if (value.length >= 2 && value.startsWith('"') && value.endsWith('"')) value = value.slice(1, -1)
    else if (value.length >= 2 && value.startsWith("'") && value.endsWith("'")) value = value.slice(1, -1)
    meta[key] = value
  }
  return meta
}

/** Read SKILL.md and split frontmatter from the instruction body the model receives. */
async function readSkillDocument() {
  const raw = await readFile(SKILL_FILE_URL, 'utf8')
  const text = raw.replace(/^\uFEFF/, '')
  const match = /^---\r?\n([\s\S]*?)\r?\n---[ \t]*\r?\n?/.exec(text)
  if (match === null) return { description: FALLBACK_DESCRIPTION, content: text }
  const meta = parseFrontmatter(match[1])
  const description = typeof meta.description === 'string' && meta.description.trim() !== ''
    ? meta.description.trim()
    : FALLBACK_DESCRIPTION
  return { description, content: text.slice(match[0].length).replace(/^\s+/, '') }
}

/** @type {import('@deepseek-ai/dsh-skill').SkillProvider} */
const provider = {
  name: PROVIDER_NAME,
  async list() {
    const { description } = await readSkillDocument()
    return [{
      name: SKILL_NAME,
      description,
      invocation: INVOCATION,
      provider: PROVIDER_NAME,
      source: 'bundled',
      resourceBase: RESOURCE_BASE,
      rank: SKILL_RANK,
      locator: SKILL_FILE_URL,
    }]
  },
  async get(candidate) {
    if (candidate.name !== SKILL_NAME) return undefined
    const { description, content } = await readSkillDocument()
    return {
      name: SKILL_NAME,
      description,
      invocation: INVOCATION,
      provider: PROVIDER_NAME,
      source: 'bundled',
      resourceBase: RESOURCE_BASE,
      content,
    }
  },
}

/** Cordis plugin name for this bundle row. */
export const name = 'kindle-frame-skill'

/** The skill registry service must exist before the provider can register. */
export const inject = ['skills']

/** Register the Kindle skill provider on the Host skill registry. */
export function apply(ctx) {
  ctx.skills.registerProvider(() => provider)
}
