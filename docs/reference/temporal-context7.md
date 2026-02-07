# Temporal TypeScript Reference (Context7)

Last updated: 2026-02-07
Primary source: `/temporalio/sdk-typescript` via Context7.

## Core setup pattern
1. `@temporalio/client`: connect to Temporal server and start/signal workflows.
2. `@temporalio/worker`: register workflows + activities and run worker process.
3. `@temporalio/workflow`: deterministic workflow code (`proxyActivities`, signals, queries, updates).

## Key design rules for this project
- Keep workflow code deterministic and side-effect free.
- Put file system, git, container, and CLI invocations into activities.
- Use activity retry + timeout policies for transient infra failures.
- Keep package-level retry logic in app workflow state (max attempts, escalate).

## Minimal worker skeleton
```ts
import { Worker } from '@temporalio/worker';
import * as activities from './activities';

const worker = await Worker.create({
  taskQueue: 'temptagent',
  workflowsPath: require.resolve('./workflows'),
  activities,
});

await worker.run();
```

## Minimal client skeleton
```ts
import { Client, Connection } from '@temporalio/client';

const connection = await Connection.connect({ address: 'localhost:7233' });
const client = new Client({ connection, namespace: 'default' });
```

## Source links
- [Context7 library: /temporalio/sdk-typescript](https://context7.com/temporalio/sdk-typescript)
- [Temporal TypeScript SDK](https://github.com/temporalio/sdk-typescript)
