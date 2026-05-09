import { useState } from "react";
import { fetchPrediction } from "./api";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
} from "recharts";

function App() {
  const [form, setForm] = useState({
    name: "",
    dob: "",
    mobile: "",
    time_of_birth: "",
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setForm((prev) => ({
      ...prev,
      [e.target.name]: e.target.value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const data = await fetchPrediction({
        ...form,
        time_of_birth: form.time_of_birth || null,
      });
      setResult(data);
    } catch (err) {
      setError("Could not fetch prediction. Make sure backend is running.");
    } finally {
      setLoading(false);
    }
  };

  const chartData = result
    ? [
        { name: "Birth", value: result.numerology.birth_number || 0 },
        { name: "Destiny", value: result.numerology.destiny_number || 0 },
        { name: "Name", value: result.numerology.name_number || 0 },
        { name: "Mobile", value: result.numerology.mobile_number || 0 },
      ]
    : [];

  return (
    <div style={{ padding: "24px", fontFamily: "Arial, sans-serif", maxWidth: "1200px", margin: "0 auto" }}>
      <h1>Astrology + Numerology Dashboard</h1>

      <form onSubmit={handleSubmit} style={{ display: "grid", gap: "12px", maxWidth: "500px", marginBottom: "24px" }}>
        <input name="name" placeholder="Name" value={form.name} onChange={handleChange} required />
        <input name="dob" placeholder="DOB (DD/MM/YYYY)" value={form.dob} onChange={handleChange} required />
        <input name="mobile" placeholder="Mobile Number" value={form.mobile} onChange={handleChange} required />
        <input name="time_of_birth" placeholder="Time of Birth (HH:MM)" value={form.time_of_birth} onChange={handleChange} />
        <button type="submit">{loading ? "Loading..." : "Get Prediction"}</button>
      </form>

      {error && <p>{error}</p>}

      {result && (
        <div style={{ display: "grid", gap: "20px" }}>
          <section style={{ border: "1px solid #ddd", padding: "16px", borderRadius: "12px" }}>
            <h2>Numerology Prediction</h2>
            <p><strong>Summary:</strong> {result.numerology.summary}</p>
            <p><strong>Planet:</strong> {result.numerology.planet}</p>
            <p><strong>Lucky Day:</strong> {result.numerology.lucky_day}</p>
            <p><strong>Traits:</strong> {result.numerology.traits.join(", ")}</p>
            <p><strong>Strengths:</strong> {result.numerology.strengths.join(", ")}</p>
            <p><strong>Weaknesses:</strong> {result.numerology.weaknesses.join(", ")}</p>
          </section>

          <section style={{ border: "1px solid #ddd", padding: "16px", borderRadius: "12px" }}>
            <h2>Change Suggestions</h2>
            <p><strong>Name Suggestion:</strong> {result.suggestions.name_change}</p>
            <p><strong>Phone Suggestion:</strong> {result.suggestions.phone_change}</p>
          </section>

          <section style={{ border: "1px solid #ddd", padding: "16px", borderRadius: "12px" }}>
            <h2>Simple Astrology Prediction</h2>
            <p><strong>Zodiac Sign:</strong> {result.astrology.zodiac_sign}</p>
            <p><strong>Birth Time Bucket:</strong> {result.astrology.birth_time_bucket}</p>
            <p><strong>Today's Day:</strong> {result.astrology.today_day}</p>
            <p><strong>Today's Planet:</strong> {result.astrology.today_planet}</p>
            <p><strong>Prediction:</strong> {result.astrology.prediction}</p>
          </section>

          <section style={{ border: "1px solid #ddd", padding: "16px", borderRadius: "12px" }}>
            <h2>4 Week Prediction</h2>
            {result.weekly_prediction.map((item) => (
              <div key={item.week} style={{ marginBottom: "12px" }}>
                <strong>Week {item.week}</strong> — {item.theme}: {item.prediction}
              </div>
            ))}
          </section>

          <section style={{ border: "1px solid #ddd", padding: "16px", borderRadius: "12px" }}>
            <h2>Number Chart</h2>
            <div style={{ width: "100%", height: 300 }}>
              <ResponsiveContainer>
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="value" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}

export default App;