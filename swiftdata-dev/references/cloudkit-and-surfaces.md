# CloudKit and multiple entrypoints

## Inspect configuration before changing the model

Record the store URL or group-container selection, schema, CloudKit database
selection, relevant entitlements, and target-specific initialization. A capability
can cause automatic CloudKit selection; use `cloudKitDatabase: .none` for
deliberately local test/preview stores. Keep development and production CloudKit
environments distinct.

Automatic CloudKit sync has a narrower model contract than a local store:

| Model feature | CloudKit-backed requirement |
| --- | --- |
| Attributes | Optional, or supplied with a compatible model default; an initializer argument default alone is not schema evidence |
| Relationships | Optional, with resolvable inverses; specify an inverse when inference is ambiguous |
| Uniqueness | Unique constraints are unsupported; `#Unique` does not make them cloud-compatible |
| Delete rules | `.deny` is unsupported |
| Related changes | Synchronization is not atomic; related records may arrive separately |

These storage constraints do not require every scalar property to be optional
or determine the app's validation and editing architecture.
See [Syncing model data across a person's devices](https://developer.apple.com/documentation/swiftdata/syncing-model-data-across-a-persons-devices)
and [Creating a Core Data Model for CloudKit](https://developer.apple.com/documentation/coredata/creating-a-core-data-model-for-cloudkit).
The uniqueness and relationship restrictions predate SwiftData; Apple's
[WWDC22 schema session](https://developer.apple.com/videos/play/wwdc2022/10120/)
describes them for Core Data with CloudKit. That history explains the storage
constraint without establishing how fully early SwiftData materials explained it.
Attribute-default validation also appears in the dated
[CloudKit migration report](known-issues.md#cloudkit-startup-during-migration);
its startup workaround later failed on another runtime.

## Local save and remote convergence

Do not present `save()` returning as proof that another device has the data.
During sync diagnosis, distinguish local fetch results, pending imports, and
partially arrived relationships. A fetch-then-insert check on one device does
not establish distributed uniqueness. Check local save, remote export/import,
and reader refresh separately, including the relevant offline/account state.
Local rollback cannot rewind changes exported by earlier commits.

Once promoted, the CloudKit production schema is additive; local schema migration
alone does not authorize incompatible server-schema changes. Inspect the deployed
schema and release compatibility before planning removals or representation
changes. Production record types and fields cannot be renamed or deleted.
Local migration metadata is not a CloudKit field alias; see the
[rename decision](#renaming-a-synced-property) below. Check existing local stores,
fresh imports from the deployed cloud schema, and older supported clients.

If product behavior requires uniqueness across devices, define duplicate and
conflict semantics before selecting an application-level strategy. A UUID field
or local fetch-before-insert check alone does not enforce one record per domain
key across offline devices.

Treat development-schema initialization and production deployment as
separate actions with their own authorization. Do not deploy or reset CloudKit
as part of an ordinary local implementation check.

## Verifying the CloudKit representation

SwiftData uses Core Data's mirroring for automatic sync. During release review,
compare the candidate model with the fields and types in the intended container
and environment. For initial schema setup, use the same model with
[Apple's SwiftData procedure](https://developer.apple.com/documentation/swiftdata/syncing-model-data-across-a-persons-devices).
Ordinary development writes can create fields as values arrive. Seeing every
record type after a small sample write leaves optional fields that were nil and
alternate representations untested. Production rejects writes that require a
new field. [Schema deployment](https://developer.apple.com/documentation/cloudkit/deploying-an-icloud-container-s-schema)
copies definitions and indexes without copying development records.

One stored property can have two CloudKit fields. Core Data maps variable-length
attributes (strings, binary data, and transformables) to an inline field such as
`CD_payload` and an asset field such as `CD_payload_ckAsset`. The framework
chooses the representation during serialization. SwiftData's
[`externalStorage`](https://developer.apple.com/documentation/swiftdata/schema/attribute/option/externalstorage)
controls local storage placement. It does not force CloudKit to use an asset.
[Apple's record mapping](https://developer.apple.com/documentation/coredata/reading-cloudkit-records-for-core-data)
describes the transition. [WWDC19](https://developer.apple.com/videos/play/wwdc2019/202/)
gave roughly 750 KB for an individual value and 1 MB for the whole record as
examples of when assets appear. Treat the former as a historical observation
and account for sibling fields before drawing conclusions from a byte count.

When verifying an affected field, use inputs the app actually accepts. Populate
the optional value or exercise both a small and a large representation through
the normal save path. For a generated derivative, measure the bytes the app
produces from the source. Pixel dimensions alone do not bound the encoded size
tightly enough to predict the storage path. Include long free text if the app
accepts it. Inspect the field name and type in Development, then fetch the
specific record from the intended database and zone. For binary fidelity,
compare the downloaded bytes or their digest with the locally saved bytes
after processing. A matching server record verifies that export. A second
client import is separate evidence when cross-device behavior is in scope.

## Renaming a synced property

Separate the Swift-facing API name, stored model attribute name, and deployed
CloudKit field name. `@Attribute(originalName:)` identifies the previous attribute
for local schema migration; it does not promise to keep the old CloudKit key.
Apple documents the default Core Data mapping as `CD_[attribute.name]` in
[Reading CloudKit Records for Core Data](https://developer.apple.com/documentation/coredata/reading-cloudkit-records-for-core-data).
The [WWDC22 schema session](https://developer.apple.com/videos/play/wwdc2022/10120/)
explicitly separates local migration from CloudKit schema evolution. Apple's
[WWDC25 rename example](https://developer.apple.com/videos/play/wwdc2025/291/)
demonstrates local migration syntax, not compatibility with old CloudKit fields.

For a naming-only refactor, consider keeping the stored attribute unchanged and
exposing a computed property with the clearer name. Keep fetch predicates and
sort descriptors on the persisted property; a computed alias is not a persisted
query key. This avoids a cloud schema change without forbidding Swift API renames.

Adding a new stored field while retaining the old one is a different, additive
migration. Plan for old clients writing the old field and records arriving after
local migration. A one-time `didMigrate` copy does not reconcile those changes.
Define the authoritative value and ongoing compatibility behavior before adopting
dual fields. A new container or custom store/sync is a separate architecture and
migration project, not a small rename switch.

No supported field-alias switch for the default SwiftData CloudKit store was
identified in the September 2026 review. Treat this as an API/evidence boundary,
not proof that every custom persistence design is technically impossible. If a
new API or workaround is proposed, verify its documented contract and actual
exported keys, migration of existing data, fresh cloud imports, and supported
old/new clients before changing the conclusion. Successful local migration or
successful export alone does not prove the field identity was preserved.

See the [cloud-field diagnostic scenario](known-issues.md#cloudkit-field-name-after-a-local-attribute-rename).
Distinguish a scalar attribute from a relationship when evaluating community
reports; `@Relationship(originalName:)` is the relationship migration API.

## App Groups, widgets, and App Intents

An App Group provides shared storage access, not a shared `ModelContext`. Each
process needs a compatible schema/configuration and its own context. Verify
entitlements and resolved locations across readers and writers. Decide which
process owns migration and sync; include the case where a widget launches before
the updated main app. Do not assume an extension's execution budget permits
migration, large fetches, or a complete network round trip.
See the [SwiftData group lab](https://developer.apple.com/videos/play/wwdc2026/8017/).

For widget and App Intent lookups, resolve a model in that process's context
and handle deletion since an identifier was selected. Do not pass a live model
instance between processes or assume an identifier from an independent store
resolves locally. Consult current WidgetKit/App Intents guidance for their
execution and refresh behavior; this skill does not prescribe a shared use-case
layer or companion-device transfer strategy.

Build and test affected surfaces separately. App-only compilation does not
establish signed App Group access, extension startup, intent execution, or
two-device CloudKit behavior.
