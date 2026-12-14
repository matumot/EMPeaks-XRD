# 5. GUI (empeaks deck)

EMPeaks comes with a browser-based GUI (**EMPeaks Deck**, built with Streamlit). You can load data, choose a model, and fit while viewing the plots.

## Starting

```powershell
empeaks deck
```

Your browser opens `http://localhost:8501`. If it does not open, open this URL yourself. To change the port, use `empeaks deck --port 8502`. To quit, press Ctrl+C in the terminal.

Use "Language" at the top left to switch between English and 日本語.

## Workflow

1. **Data Upload**: Load a CSV or Excel (`.xlsx`) file from the left panel.
2. **Data Dashboard**: Choose the columns for "X Variable" and "Y Variable". Narrow the fitting range with "x Range Slider".
3. **EMPeaks Parameters** (left panel)
   - Select Mixture Model: Gaussian, Lorentzian, pseudo-Voigt, Doniach–Šunjić, Voigt, TSDC
   - K (Component Number) (number of peaks, 1 to 10)
   - Select Background Model: none, uniform, linear, squareroot, ramp_sum, b_spline (for B-spline and Ramp-Sum, their settings also appear)
   - Fitting Method: sampling (several trials from random initial values) or deterministic_annealing (also set Dirichlet Alpha). For TSDC, you can also choose leastsq and others.
   - Input Trial Frequency, Convergence Threshold, Max Iteration
4. Press **Start Optimization**.
5. **Fitting Dashboard**: Use checkboxes to show or hide the total model, each individual peak, and the background. The log-likelihood, RMSE, and processing time are also shown.
6. **Export**: Download the fit result (JSON) and the plot data (CSV).

::: info The XRD extension is not yet in the GUI
The XRD extension (constraints by peak table, crystallinity, batch processing) is currently available from the command line (`empeaks xrd`) and from Python.
:::
