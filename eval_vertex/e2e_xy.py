"""E2E NNVtx extended with a PV transverse-position (x, y) head.

The z0 / association part is ngtagger.train.nnvtx.build_e2e_model verbatim
(weight NN -> soft z0 histogram -> Conv1D pattern NN -> soft-argmax z0;
assoc NN on |dz| + features). The added head:

  w_i   = softplus(MLP_xy(xy_features_i)) * assoc_i * mask_i * gate_i
  solve   min_{x,y} sum_i w_i (d0_i - x sin(phi_i) + y cos(phi_i))^2 + lam (x^2 + y^2)

i.e. the vertex-dxy-kernel least-squares (docs/vertex-dxy-kernel.md, TTTrack
convention d0 = x sin(phi) - y cos(phi)) with learned per-track weights, the
association probability as a soft PV-track selection, and a learned ridge lam
toward the beamspot centre (inputs are beamspot-centred beforehand). lam is
the Bayesian beamspot pseudo-measurement; lam_mode="zero" pins it at ~0 so the
head must work from the tracks alone. Closed-form 2x2 solve: differentiable,
fixed-latency, hls4ml-plausible (sums + one divide).

Units inside the model: d0 and (x, y) in units of 10 um (cm * 1e3).
"""
from __future__ import annotations

import numpy as np

from ngtagger.train.nnvtx import HISTO_MAX, HISTO_MIN, HISTO_WIDTH, N_BINS

XY_SCALE = 1e3  # cm -> 10 um units


def build_e2e_xy(n_feat: int, n_xy_feat: int, max_tracks: int, lam_mode: str = "learn",
                 weight_layers=(10, 10), pattern_filters=(16, 16), assoc_layers=(20, 20),
                 xy_layers=(10, 10), soft_sigma: float = HISTO_WIDTH):
    import keras
    from keras import layers, ops

    z0_in = keras.Input((max_tracks,), name="trk_z0")
    feat_in = keras.Input((max_tracks, n_feat), name="trk_features")
    mask_in = keras.Input((max_tracks,), name="trk_mask")
    d0_in = keras.Input((max_tracks,), name="trk_d0")        # 10 um units, beamspot-centred
    phi_in = keras.Input((max_tracks,), name="trk_phi")
    gate_in = keras.Input((max_tracks,), name="trk_gate")    # fixed prompt gate (0/1)
    xyf_in = keras.Input((max_tracks, n_xy_feat), name="trk_xy_features")

    # ---- z0 + association: identical to nnvtx.build_e2e_model
    w = feat_in
    for i, width in enumerate(weight_layers):
        w = layers.Dense(width, activation="relu", name=f"weight_dense_{i}")(w)
    trk_weight = layers.Dense(1, activation="relu", name="weight_out")(w)
    trk_weight = layers.Lambda(lambda t: t[0][..., 0] * t[1], name="masked_weight")([trk_weight, mask_in])
    centers = np.linspace(HISTO_MIN + HISTO_WIDTH / 2, HISTO_MAX - HISTO_WIDTH / 2, N_BINS).astype("float32")

    def soft_hist(args):
        z0, wgt = args
        d = ops.expand_dims(z0, -1) - centers[None, None, :]
        k = ops.exp(-0.5 * (d / soft_sigma) ** 2)
        return ops.sum(ops.expand_dims(wgt, -1) * k, axis=1)

    hist = layers.Lambda(soft_hist, name="soft_histogram")([z0_in, trk_weight])
    p = layers.Reshape((N_BINS, 1))(hist)
    for i, f in enumerate(pattern_filters):
        p = layers.Conv1D(f, 3, padding="same", activation="relu", name=f"pattern_conv_{i}")(p)
    logits = layers.Reshape((N_BINS,))(layers.Conv1D(1, 3, padding="same", name="pattern_logits")(p))
    probs = layers.Softmax(name="pattern_softmax")(logits)
    z0_pred = layers.Lambda(lambda pr: ops.sum(pr * centers[None, :], axis=-1, keepdims=True), name="pv_z0")(probs)
    dz = layers.Lambda(lambda t: ops.abs(t[0] - t[1]), name="abs_dz")([z0_in, z0_pred])
    a = layers.Concatenate(name="assoc_features")([layers.Reshape((max_tracks, 1))(dz), feat_in])
    for i, width in enumerate(assoc_layers):
        a = layers.Dense(width, activation="relu", name=f"assoc_dense_{i}")(a)
    assoc = layers.Dense(1, activation="sigmoid", name="assoc_raw")(a)
    assoc = layers.Lambda(lambda t: t[0][..., 0] * t[1], name="assoc_out")([assoc, mask_in])

    # ---- transverse head
    x = xyf_in
    for i, width in enumerate(xy_layers):
        x = layers.Dense(width, activation="relu", name=f"xy_dense_{i}")(x)
    wxy = layers.Dense(1, activation="softplus", name="xy_weight")(x)
    wxy = layers.Lambda(lambda t: t[0][..., 0] * t[1] * t[2] * t[3], name="xy_w")([wxy, assoc, mask_in, gate_in])

    class Ridge(layers.Layer):
        def build(self, input_shape):
            self.raw = self.add_weight(shape=(), initializer=keras.initializers.Constant(0.0),
                                       trainable=(lam_mode == "learn"), name="lam_raw")

        def call(self, t):
            wgt, d0, phi = t
            s, c = ops.sin(phi), ops.cos(phi)
            lam = (ops.softplus(self.raw) if lam_mode == "learn" else 0.0) + 1e-3
            Sss = ops.sum(wgt * s * s, axis=1) + lam
            Scc = ops.sum(wgt * c * c, axis=1) + lam
            Ssc = ops.sum(wgt * s * c, axis=1)
            bs = ops.sum(wgt * d0 * s, axis=1)
            bc = ops.sum(wgt * d0 * c, axis=1)
            det = Sss * Scc - Ssc * Ssc
            xv = (Scc * bs - Ssc * bc) / det
            yv = (Ssc * bs - Sss * bc) / det
            return ops.stack([xv, yv], axis=-1)

    xy = Ridge(name="pv_xy")([wxy, d0_in, phi_in])
    model = keras.Model([z0_in, feat_in, mask_in, d0_in, phi_in, gate_in, xyf_in],
                        [z0_pred, assoc, xy], name="e2e_nnvtx_xy")
    return model
