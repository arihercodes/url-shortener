import React, { useState } from 'react';
import { Line, Pie, Bar } from 'react-chartjs-2';
import Modal from 'react-modal';
import { 
  Chart as ChartJS, 
  CategoryScale, 
  LinearScale, 
  PointElement, 
  LineElement, 
  Title, 
  Tooltip, 
  Legend, 
  ArcElement,
  BarElement,
  BarController
} from 'chart.js';

ChartJS.register(
  CategoryScale, 
  LinearScale, 
  PointElement, 
  LineElement, 
  Title, 
  Tooltip, 
  Legend, 
  ArcElement,
  BarElement,
  BarController
);

Modal.setAppElement('#root');

function AnalyticsCharts({ data }) {
  const [modalIsOpen, setModalIsOpen] = useState(false);
  const [modalChart, setModalChart] = useState(null);
  const [modalTitle, setModalTitle] = useState('');

  const openModal = (chartType, title) => {
    setModalChart(chartType);
    setModalTitle(title);
    setModalIsOpen(true);
  };

  const closeModal = () => {
    setModalIsOpen(false);
    setModalChart(null);
  };

  const totalClicks = data?.total_clicks ?? 0;
  const clicksOverTime = data?.clicks_over_time ?? [];
  const topCountries = data?.top_countries ?? [];
  const topReferrers = data?.top_referrers ?? [];
  const devices = data?.devices ?? {};

  const hasLineData = clicksOverTime.length > 0;
  const lineData = {
    labels: clicksOverTime.map(d => d.date),
    datasets: [
      {
        label: 'Clicks',
        data: clicksOverTime.map(d => d.count),
        fill: false,
        borderColor: 'rgb(75, 192, 192)',
        tension: 0.1,
      },
    ],
  };

  const pieData = {
    labels: topCountries.length ? topCountries.map(c => c.country) : ['No data'],
    datasets: [
      {
        data: topCountries.length ? topCountries.map(c => c.clicks) : [1],
        backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF'],
      },
    ],
  };

  const referrerData = {
    labels: topReferrers.length ? topReferrers.map(r => r.referrer) : ['No data'],
    datasets: [
      {
        label: 'Clicks',
        data: topReferrers.length ? topReferrers.map(r => r.clicks) : [0],
        backgroundColor: 'rgba(54, 162, 235, 0.5)',
      },
    ],
  };

  const deviceData = {
    labels: Object.keys(devices).length ? Object.keys(devices) : ['No data'],
    datasets: [
      {
        data: Object.keys(devices).length ? Object.values(devices) : [1],
        backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56'],
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: true,
    plugins: {
      legend: { position: 'top' },
      tooltip: { enabled: true },
    },
  };

  const modalChartOptions = {
    ...chartOptions,
    maintainAspectRatio: false,
    responsive: true,
  };

  return (
    <div className="analytics-section">
      <div className="total-clicks">
        <h3>Total Clicks: {totalClicks}</h3>
      </div>

      <div className="chart-grid">
        {/* Clicks Over Time */}
        <div className="chart-card" onClick={hasLineData ? () => openModal('line', 'Clicks Over Time') : null}>
          <h4>Clicks Over Time</h4>
          {hasLineData ? (
            <Line data={lineData} options={chartOptions} />
          ) : (
            <div style={{ height: '200px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#999' }}>
              No click data yet
            </div>
          )}
        </div>

        {/* Top Countries */}
        <div className="chart-card" onClick={() => openModal('pie', 'Top Countries')}>
          <h4>Top Countries</h4>
          <Pie data={pieData} options={chartOptions} />
        </div>

        {/* Top Referrers */}
        <div className="chart-card" onClick={() => openModal('bar', 'Top Referrers')}>
          <h4>Top Referrers</h4>
          <Bar data={referrerData} options={chartOptions} />
        </div>

        {/* Devices */}
        <div className="chart-card" onClick={() => openModal('device', 'Devices')}>
          <h4>Devices</h4>
          <Pie data={deviceData} options={chartOptions} />
        </div>
      </div>

      <Modal
        isOpen={modalIsOpen}
        onRequestClose={closeModal}
        contentLabel="Zoomed Chart"
        className="chart-modal"
        overlayClassName="chart-modal-overlay"
      >
        <div className="modal-content">
          <h2>{modalTitle}</h2>
          <div style={{ height: '500px' }}>
            {modalChart === 'line' && <Line data={lineData} options={modalChartOptions} />}
            {modalChart === 'pie' && <Pie data={pieData} options={modalChartOptions} />}
            {modalChart === 'bar' && <Bar data={referrerData} options={modalChartOptions} />}
            {modalChart === 'device' && <Pie data={deviceData} options={modalChartOptions} />}
          </div>
          <button className="modal-close" onClick={closeModal}>Close</button>
        </div>
      </Modal>
    </div>
  );
}

export default AnalyticsCharts;