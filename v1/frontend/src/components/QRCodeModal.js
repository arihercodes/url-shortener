import React, { useState, useEffect } from 'react';
import Modal from 'react-modal';
import api from '../api';

function QRCodeModal({ shortCode }) {
  const [isOpen, setIsOpen] = useState(false);
  const [qrCodeUrl, setQrCodeUrl] = useState('');

  useEffect(() => {
    // Set the root element for accessibility once
    Modal.setAppElement('#root');
  }, []);

  const openModal = async () => {
    setQrCodeUrl(`${api.defaults.baseURL}/qr/${shortCode}`);
    setIsOpen(true);
  };

  const closeModal = () => setIsOpen(false);

  return (
    <>
      <button onClick={openModal}>QR Code</button>
      <Modal isOpen={isOpen} onRequestClose={closeModal}>
        <h2>QR Code for {shortCode}</h2>
        <img src={qrCodeUrl} alt="QR Code" />
        <button onClick={closeModal}>Close</button>
      </Modal>
    </>
  );
}

export default QRCodeModal;