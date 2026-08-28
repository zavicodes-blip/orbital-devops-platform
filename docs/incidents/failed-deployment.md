# Failed Kubernetes Deployment and Rollback

## Scenario

I intentionally changed the Kubernetes Deployment to use a container image that did not exist:

`orbital-mission-service:v2-broken`

The goal was to practice troubleshooting a failed deployment and recovering the service.

## What Happened

After changing the image, Kubernetes created a new pod for the updated Deployment.

The new pod could not start and entered these states:

- `ErrImagePull`
- `ImagePullBackOff`

The two existing healthy pods continued running while Kubernetes attempted the new rollout.

## Troubleshooting

I first checked the pod status:

```bash
kubectl get pods -n orbital