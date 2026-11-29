from ..extensions import db

class Population(db.Model):
    __tablename__ = "populations"

    id = db.Column(db.Integer, primary_key=True)
    province_id = db.Column(db.Integer, db.ForeignKey('provinces.id'), nullable=False)
    
    region_type = db.Column(db.String, nullable=False) 
    #"city", "town", "rural"

    region_name = db.Column(db.String, nullable=False)
    #unique per province

    population_size = db.Column(db.Integer, nullable=False)
    growth_rate = db.Column(db.Float, nullable=False, server_default="0.1275")
    happiness = db.Column(db.Integer, nullable=False, server_default="70")

    province = db.relationship("Province", back_populates='populations')

    __table_args__ = (db.UniqueConstraint('province_id', 'region_name', name="uq_province_region_name"),)

